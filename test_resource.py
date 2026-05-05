import asyncio

from app.tools.resources import search_learning_resources


async def main():
    print("Mencari resource tentang 'Python'...")
    try:
        result = search_learning_resources.invoke(
            {"topic": "Mandarin Language", "level": "beginner", "format_preference": "all"}
        )
        print("\n=== HASIL ===")
        print(result)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
