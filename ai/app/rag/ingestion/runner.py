import asyncio
import logging
import shutil
import tempfile
from pathlib import Path

from app.database import AsyncSessionLocal, engine
from app.dependencies.rag import get_knowledge_ingestion_service

logger = logging.getLogger(__name__)

EXCLUDED_FILES = {
    "readme.md",
    "source_registry.md",
}


def ignore_knowledge_files(directory, filenames):
    return [filename for filename in filenames if filename.lower() in EXCLUDED_FILES]


async def run_ingestion():

    knowledge_directory = Path("knowledge")

    try:
        if not knowledge_directory.exists():
            raise FileNotFoundError(
                f"Knowledge directory not found: {knowledge_directory}"
            )

        with tempfile.TemporaryDirectory() as temp_dir:
            filtered_directory = Path(temp_dir) / "knowledge"

            shutil.copytree(
                knowledge_directory,
                filtered_directory,
                ignore=ignore_knowledge_files,
            )

            async with AsyncSessionLocal() as session:
                service = get_knowledge_ingestion_service(session)

                # Phase 1: Load, chunk and generate embeddings.
                logger.info("Starting knowledge preparation")

                prepared_documents = await service.prepare_directory(filtered_directory)

                if not prepared_documents:
                    logger.warning("No knowledge documents found")
                    return

                logger.info(
                    "Prepared %d documents",
                    len(prepared_documents),
                )

                # Phase 2: Persist everything atomically.
                logger.info("Starting database persistence")

                async with session.begin():
                    result = await service.persist_documents(prepared_documents)

                logger.info("Knowledge ingestion completed successfully")
                logger.info(
                    "Documents processed: %d",
                    result["documents_processed"],
                )
                logger.info(
                    "Chunks created: %d",
                    result["chunks_created"],
                )

    except Exception:
        logger.exception("Knowledge ingestion failed")
        raise

    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    asyncio.run(run_ingestion())
