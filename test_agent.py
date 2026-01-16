"""
Test script for Junaid agent functionality.
Run this to verify the agent is working correctly.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.junaid_agent import JunaidAgent


async def test_agent():
    """Test the Junaid agent with sample inputs."""
    print("=" * 50)
    print("Testing Junaid Fault Detection Agent")
    print("=" * 50)
    print()

    # Initialize agent
    print("1. Initializing agent...")
    agent = JunaidAgent(tts_enabled=False)
    print("✓ Agent initialized")
    print()

    # Test 1: Greeting
    print("2. Testing greeting...")
    result = await agent.process_input(user_input="Hello Junaid", mode="text")
    print(f"✓ Response: {result['messages'][-1].content}")
    print()

    # Test 2: Inspection command (without image)
    print("3. Testing inspection command...")
    result = await agent.process_input(
        user_input="Please inspect this component for defects", mode="text"
    )
    print(f"✓ Vision Analysis: {result.get('vision_analysis', 'No analysis')}")
    print()

    # Test 3: Arm control command
    print("4. Testing arm control...")
    result = await agent.process_input(user_input="Pick up the component", mode="text")
    arm_status = result.get("arm_status", {})
    print(
        f"✓ Arm Status: {arm_status.get('last_result', {}).get('message', 'No status')}"
    )
    print()

    print("=" * 50)
    print("All tests completed successfully!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_agent())
