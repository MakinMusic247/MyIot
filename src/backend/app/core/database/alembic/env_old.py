# from dotenv import load_dotenv
# import os
# from alembic import context

# config = context.config
# config.set_main_option("sqlalchemy.url", os.environ["PG_DATABASE_URL"])

# load_dotenv()


# # Override database URL from environment
# db_url = os.getenv("PG_DATABASE_URL")
# if not db_url:
#     raise RuntimeError("DATABASE_URL is not set")
# config.set_main_option("sqlalchemy.url", db_url)

# # Import models (critical!)
# from app.core.database.database import Base
# from app.core.database import models  # This registers all models

# target_metadata = Base.metadata
