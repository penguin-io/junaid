#!/usr/bin/env python3
"""
Test script to send images to Gemma VLM API for defect detection.
Uses the OpenRouter API to analyze images for faults and defects.
"""

import asyncio
import base64
import httpx
from pathlib import Path


OPENROUTER_API_KEY = (
    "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"
)
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemma-3-27b-it:free"


def encode_image_to_base64(image_path: str) -> str:
    """Read an image file and encode it to base64."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


async def analyze_image_for_defects(image_path: str) -> str:
    """
    Send an image to Gemma VLM API for defect analysis.

    Args:
        image_path: Path to the image file

    Returns:
        Analysis result as string
    """
    print(f"\n{'=' * 70}")
    print(f"Analyzing: {image_path}")
    print(f"{'=' * 70}\n")

    # Check if file exists
    if not Path(image_path).exists():
        return f"Error: Image file not found: {image_path}"

    # Encode image to base64
    try:
        image_base64 = encode_image_to_base64(image_path)
        image_url = f"data:image/jpeg;base64,{image_base64}"
    except Exception as e:
        return f"Error encoding image: {e}"

    # Prepare the prompt
    prompt = """Analyze this image for any faults, defects, or anomalies. 

Please provide:
1. A general description of what you see
2. Any visible defects, damages, or irregularities
3. The severity of any issues found (minor, moderate, severe)
4. Specific locations of defects if applicable
5. Recommendations for next steps

Be thorough and detailed in your analysis."""

    # Prepare the API request
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ],
    }

    # Make the API call
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            print("Sending request to OpenRouter API...")
            print(f"Model: {MODEL}")
            print("Waiting for response...\n")

            response = await client.post(
                API_URL,
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )

            response.raise_for_status()
            result = response.json()

            # Extract the analysis from the response
            if "choices" in result and len(result["choices"]) > 0:
                analysis = result["choices"][0]["message"]["content"]
                return analysis
            else:
                return "Error: No response from API"

    except httpx.TimeoutException:
        return "Error: Request timed out"
    except httpx.HTTPStatusError as e:
        return f"Error: HTTP {e.response.status_code} - {e.response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


async def analyze_multiple_images(image_paths: list[str]):
    """Analyze multiple images sequentially."""
    results = {}

    for image_path in image_paths:
        result = await analyze_image_for_defects(image_path)
        results[image_path] = result

        # Print the result
        print("ANALYSIS RESULT:")
        print("-" * 70)
        print(result)
        print("-" * 70)
        print()

    return results


async def main():
    """Main function to analyze test images."""
    print("\n" + "=" * 70)
    print("GEMMA VLM DEFECT DETECTION TEST")
    print("=" * 70)

    # Images to analyze
    images = ["/tmp/pic1.jpg", "/tmp/pic2.jpg"]

    # Check which images exist
    existing_images = [img for img in images if Path(img).exists()]
    missing_images = [img for img in images if not Path(img).exists()]

    if missing_images:
        print("\n⚠️  WARNING: The following images were not found:")
        for img in missing_images:
            print(f"   - {img}")
        print("\nTip: Place your images at /tmp/pic1.jpg and /tmp/pic2.jpg")
        print("     or modify the image paths in this script.\n")

    if not existing_images:
        print("\n❌ No images found to analyze!")
        print("\nPlease ensure you have images at:")
        for img in images:
            print(f"   - {img}")
        return

    print(f"\n✓ Found {len(existing_images)} image(s) to analyze\n")

    # Analyze all existing images
    results = await analyze_multiple_images(existing_images)

    # Print summary
    print("\n" + "=" * 70)
    print("ANALYSIS SUMMARY")
    print("=" * 70)
    print(f"\nTotal images analyzed: {len(results)}")
    print("\nResults:")
    for image_path, analysis in results.items():
        print(f"\n{Path(image_path).name}:")
        # Print first 150 characters of analysis
        preview = analysis[:150] + "..." if len(analysis) > 150 else analysis
        print(f"  {preview}")

    print("\n" + "=" * 70)
    print("Test complete!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
