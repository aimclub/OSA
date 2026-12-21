import asyncio
from pathlib import Path

from osa_tool.config.settings import ConfigManager
from osa_tool.core.llm.llm import ModelHandlerFactory
from osa_tool.operations.analysis.paper_claims.openrouter_converter import (
    OpenRouterDocumentConverter,
)
from osa_tool.operations.analysis.paper_claims.pdf_splitter import PdfChunker

folder = Path("/home/ilya/OSA/parser-comparison/marker-vs-ocr-vs-mistral/W2995962548")


async def main():
    pdf = Path(folder / "thesis.pdf")
    config = ConfigManager()
    options = config.get_paper_analysis_settings().paper_claims.to_pipeline_options()
    handler = ModelHandlerFactory.build(config.get_model_settings("paper_claims"))

    with PdfChunker() as chunker:
        chunks = chunker.split(pdf, options.pages_per_chunk, show_progress=False)
        print(f"Chunks done: {len(chunks)}")
        mistral = await OpenRouterDocumentConverter(handler, "mistral-ocr").convert(
            chunks, force_refresh=True, show_progress=False
        )
        print("Mistral done")
        cloudflare = await OpenRouterDocumentConverter(
            handler, "cloudflare-ai"
        ).convert(chunks, force_refresh=True, show_progress=False)

    folder.mkdir(exist_ok=True)
    (folder / "mistral-ocr.md").write_text(mistral.markdown, encoding="utf-8")
    (folder / "cloudflare-ai.md").write_text(cloudflare.markdown, encoding="utf-8")


asyncio.run(main())
