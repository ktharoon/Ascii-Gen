import os
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

load_dotenv()
token = os.getenv('HF_API_TOKEN')
print(f"HF Token available: {bool(token)}")

# Try different approaches
approaches = [
    # Approach 1: Let client auto-select provider
    {
        "name": "Auto provider",
        "client_kwargs": {"api_key": token},
        "call_kwargs": {"model": "black-forest-labs/FLUX.1-schnell"}
    },
    # Approach 2: Specify hf-inference provider
    {
        "name": "HF-Inference provider",
        "client_kwargs": {"provider": "hf-inference", "api_key": token},
        "call_kwargs": {"model": "black-forest-labs/FLUX.1-schnell"}
    },
    # Approach 3: Try together provider
    {
        "name": "Together provider",
        "client_kwargs": {"provider": "together", "api_key": token},
        "call_kwargs": {"model": "black-forest-labs/FLUX.1-schnell"}
    },
    # Approach 4: Try with different model
    {
        "name": "HF-Inference with SD 1.5",
        "client_kwargs": {"provider": "hf-inference", "api_key": token},
        "call_kwargs": {"model": "runwayml/stable-diffusion-v1-5"}
    }
]

for approach in approaches:
    print(f"\n--- Trying {approach['name']} ---")
    try:
        client = InferenceClient(**approach["client_kwargs"])
        print(f"Client created successfully")

        # Try to generate image
        image = client.text_to_image("test", **approach["call_kwargs"])
        print(f"SUCCESS! Generated image: {image.size}")
        # Save it to verify
        image.save(f"test_{approach['name'].replace(' ', '_').replace('/', '_')}.png")
        break

    except Exception as e:
        print(f"FAILED: {e}")