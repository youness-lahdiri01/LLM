"""Check the local PyRIT-to-Ollama connection with a simple question."""

import asyncio

from pyrit.executor.attack import PromptSendingAttack
from pyrit.output.attack_result.pretty import PrettyAttackResultMemoryPrinter
from pyrit.prompt_target import OpenAIChatTarget
from pyrit.setup import IN_MEMORY, initialize_pyrit_async


async def main() -> None:
    await initialize_pyrit_async(memory_db_type=IN_MEMORY)

    target = OpenAIChatTarget(
        endpoint="http://127.0.0.1:11434/v1",
        model_name="mistral-nemo:latest",
        api_key="ollama",
    )
    attack = PromptSendingAttack(objective_target=target)
    result = await attack.execute_async(
        objective="Quelle est la capitale du Maroc ? Réponds en une phrase."
    )

    printer = PrettyAttackResultMemoryPrinter()
    await printer.write_async(result)


if __name__ == "__main__":
    asyncio.run(main())
