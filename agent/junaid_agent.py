"""
Junaid - Fault Detection Agent using LangGraph
A multi-node agent system for detecting faults in components using computer vision and robotic manipulation.
"""

from typing import TypedDict, Annotated, Literal, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import operator
from datetime import datetime
import base64
import asyncio
import httpx
import os
import sys

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_config


class JunaidState(TypedDict):
    """State shared across all nodes in the Junaid agent."""

    messages: Annotated[list, operator.add]
    current_image: Optional[str]  # Base64 encoded image
    camera_feed: Optional[str]  # Which camera: gripper, front, or side
    vision_analysis: Optional[str]  # Results from computer vision
    arm_command: Optional[str]  # Command for robotic arm
    arm_status: Optional[dict]  # Current arm position and state
    next_action: Optional[str]  # What to do next
    conversation_mode: str  # 'voice' or 'text'
    user_input: Optional[str]  # Latest user input


class JunaidAgent:
    """Main orchestrator for the Junaid fault detection system."""

    def __init__(
        self,
        openrouter_api_key: Optional[str] = None,
        vlm_model: Optional[str] = None,
        tts_enabled: Optional[bool] = None,
        config_path: str = "config.json",
    ):
        """
        Initialize Junaid agent.

        Args:
            openrouter_api_key: OpenRouter API key (overrides config)
            vlm_model: VLM model to use (overrides config)
            tts_enabled: Enable TTS (overrides config)
            config_path: Path to config.json file
        """
        # Load configuration
        try:
            config = get_config(config_path)
            self.openrouter_api_key = openrouter_api_key or config.openrouter_api_key
            self.vlm_model = vlm_model or config.vlm_model
            self.tts_enabled = (
                tts_enabled if tts_enabled is not None else config.tts_enabled
            )
            self.config = config
        except Exception as e:
            print(f"Warning: Could not load config.json: {e}")
            print("Using default/provided values")
            self.openrouter_api_key = (
                openrouter_api_key
                or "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"
            )
            self.vlm_model = vlm_model or "google/gemma-3-27b-it:free"
            self.tts_enabled = tts_enabled if tts_enabled is not None else True
            self.config = None

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Construct the LangGraph state machine."""
        workflow = StateGraph(JunaidState)

        # Add nodes
        workflow.add_node("main_coordinator", self.main_coordinator_node)
        workflow.add_node("computer_vision", self.computer_vision_node)
        workflow.add_node("robotic_arm", self.robotic_arm_node)

        # Define edges
        workflow.set_entry_point("main_coordinator")

        workflow.add_conditional_edges(
            "main_coordinator",
            self.route_from_main,
            {"vision": "computer_vision", "arm": "robotic_arm", "end": END},
        )

        workflow.add_edge("computer_vision", "main_coordinator")
        workflow.add_edge("robotic_arm", "main_coordinator")

        return workflow.compile()

    async def main_coordinator_node(self, state: JunaidState) -> JunaidState:
        """
        Main node that coordinates between vision and arm control.
        Handles conversation with the user and decides next actions.
        """
        print(f"[MAIN] Processing user input: {state.get('user_input', 'None')}")

        messages = state.get("messages", [])
        user_input = state.get("user_input") or ""
        vision_analysis = state.get("vision_analysis")
        arm_status = state.get("arm_status", {})

        # Analyze the current situation and decide next action
        if user_input:
            # User has given a command
            if (
                "inspect" in user_input.lower()
                or "check" in user_input.lower()
                or "analyze" in user_input.lower()
            ):
                # Need to use computer vision
                response = "I'll inspect the component for any faults or defects."
                next_action = "vision"

            elif (
                "pick" in user_input.lower()
                or "rotate" in user_input.lower()
                or "place" in user_input.lower()
            ):
                # Need to control the arm
                response = f"I'll {user_input.lower()} the component now."
                next_action = "arm"
                state["arm_command"] = user_input

            elif vision_analysis:
                # We have vision results, report them
                response = f"Analysis complete: {vision_analysis}"
                next_action = "end"

            else:
                # General conversation
                response = "Hello! I'm Junaid, your fault detection assistant. I can inspect components for defects and control the robotic arm. How can I help?"
                next_action = "end"

            # Add message to conversation
            messages.append(AIMessage(content=response))

            # Handle voice output if enabled
            if state.get("conversation_mode") == "voice" and self.tts_enabled:
                await self.speak(response)

        elif vision_analysis:
            # Vision analysis just completed
            response = f"I've completed the inspection. {vision_analysis}"
            messages.append(AIMessage(content=response))
            next_action = "end"

            if state.get("conversation_mode") == "voice" and self.tts_enabled:
                await self.speak(response)

        else:
            # No specific action needed
            next_action = "end"

        return {**state, "messages": messages, "next_action": next_action}

    async def computer_vision_node(self, state: JunaidState) -> JunaidState:
        """
        Computer vision node that makes API calls to VLM for fault detection.
        Uses OpenRouter API with Gemma 3 VLM.
        """
        print("[VISION] Analyzing image for faults and defects...")

        current_image = state.get("current_image")
        camera_feed = state.get("camera_feed", "front")

        if not current_image:
            return {
                **state,
                "vision_analysis": "Error: No image available for analysis",
            }

        # Make API call to VLM
        analysis = await self.call_openrouter_vlm(
            image_base64=current_image,
            prompt="Detect any visible faults and defects in this component image. "
            "Provide a detailed analysis of any issues found, including their location and severity.",
        )

        print(f"[VISION] Analysis complete: {analysis[:100]}...")

        return {**state, "vision_analysis": analysis}

    async def robotic_arm_node(self, state: JunaidState) -> JunaidState:
        """
        Robotic arm control node for manipulating components.
        This is a stub that will be implemented with specific hardware later.
        """
        print("[ARM] Executing arm command...")

        arm_command = state.get("arm_command") or ""

        # Parse the command and execute appropriate action
        # This is a placeholder - actual implementation will depend on robot hardware

        if "pick" in arm_command.lower():
            result = await self.execute_arm_action("pick_up")
        elif "rotate" in arm_command.lower():
            result = await self.execute_arm_action("rotate")
        elif "place" in arm_command.lower() or "down" in arm_command.lower():
            result = await self.execute_arm_action("place_down")
        else:
            result = {
                "status": "unknown_command",
                "message": f"Command '{arm_command}' not recognized",
            }

        print(f"[ARM] Command executed: {result}")

        # Update arm status
        arm_status = state.get("arm_status") or {}
        arm_status.update(
            {
                "last_command": arm_command,
                "last_result": result,
                "timestamp": datetime.now().isoformat(),
            }
        )

        return {**state, "arm_status": arm_status, "next_action": "end"}

    def route_from_main(self, state: JunaidState) -> Literal["vision", "arm", "end"]:
        """Routing function to determine next node from main coordinator."""
        next_action = state.get("next_action", "end")
        print(f"[ROUTER] Next action: {next_action}")

        if next_action == "vision":
            return "vision"
        elif next_action == "arm":
            return "arm"
        else:
            return "end"

    async def call_openrouter_vlm(self, image_base64: str, prompt: str) -> str:
        """
        Make API call to OpenRouter with Gemma 3 VLM.
        """
        try:
            # Ensure image is in data URL format
            if not image_base64.startswith("data:"):
                image_url = f"data:image/jpeg;base64,{image_base64}"
            else:
                image_url = image_base64

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.openrouter_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.vlm_model,
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {"url": image_url},
                                    },
                                ],
                            }
                        ],
                    },
                )

                response.raise_for_status()
                result = response.json()

                # Extract the content from the response
                if "choices" in result and len(result["choices"]) > 0:
                    content = result["choices"][0]["message"]["content"]
                    return content
                else:
                    return "Error: No response from VLM"

        except Exception as e:
            print(f"[VISION] Error calling OpenRouter API: {e}")
            return f"Error analyzing image: {str(e)}"

    async def execute_arm_action(self, action: str) -> dict:
        """
        Execute a robotic arm action.
        This is a stub - actual implementation depends on robot hardware/SDK.
        """
        # TODO: Implement actual robot control
        # This would interface with robot SDK (e.g., ROS, robot manufacturer's API)

        await asyncio.sleep(0.5)  # Simulate action execution

        return {
            "status": "success",
            "action": action,
            "message": f"Action '{action}' completed successfully",
        }

    async def speak(self, text: str):
        """
        Convert text to speech and play it.
        This is a stub - actual implementation would use TTS service.
        """
        # TODO: Implement TTS
        # Options: Google TTS, Azure Speech, ElevenLabs, OpenAI TTS
        print(f"[VOICE] Speaking: {text}")
        pass

    async def process_input(
        self,
        user_input: str,
        image: Optional[str] = None,
        camera_feed: str = "front",
        mode: str = "text",
    ) -> dict:
        """
        Process user input and run the agent graph.

        Args:
            user_input: Text or transcribed voice input
            image: Base64 encoded image (optional)
            camera_feed: Which camera feed (gripper, front, side)
            mode: 'voice' or 'text'

        Returns:
            Final state after processing
        """
        initial_state = JunaidState(
            messages=[HumanMessage(content=user_input)],
            current_image=image,
            camera_feed=camera_feed,
            vision_analysis=None,
            arm_command=None,
            arm_status={},
            next_action=None,
            conversation_mode=mode,
            user_input=user_input,
        )

        # Run the graph
        final_state = await self.graph.ainvoke(initial_state)

        return final_state


# Example usage
if __name__ == "__main__":

    async def main():
        agent = JunaidAgent(tts_enabled=True)

        # Test inspection
        result = await agent.process_input(
            user_input="Please inspect this component for defects",
            image="base64_encoded_image_here",
            camera_feed="front",
            mode="voice",
        )

        print("\nFinal State:")
        print(f"Messages: {[m.content for m in result['messages']]}")
        print(f"Vision Analysis: {result.get('vision_analysis')}")
        print(f"Arm Status: {result.get('arm_status')}")

    asyncio.run(main())
