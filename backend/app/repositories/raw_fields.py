from sqlalchemy import update, delete
from sqlalchemy.ext.asyncio import AsyncSession
import json

from ..models.job import RawField
from ..schemas.inference import SingleFieldValue


async def replace_raw_fields(session: AsyncSession, job_id: str, field_names: list[str]) -> None:
    await session.execute(delete(RawField).where(RawField.job_id == job_id))
    for index, field_name in enumerate(field_names):
        session.add(RawField(job_id=job_id, raw_name=field_name, position_index=index))

async def update_raw_fields_tags(session: AsyncSession, job_id: str, field_values: list[SingleFieldValue]) -> None:
    for field_val in field_values:
        stmt = (
            update(RawField)
            .where(RawField.job_id == job_id, RawField.raw_name == field_val.raw_field)
            .values(
                tags=json.dumps(field_val.value_tags, ensure_ascii=False) if field_val.value_tags else "[]",
                tag_evidence=field_val.reasoning
            )
        )
        await session.execute(stmt)
