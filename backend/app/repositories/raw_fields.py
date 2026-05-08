from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.job import RawField


async def replace_raw_fields(session: AsyncSession, job_id: str, field_names: list[str]) -> None:
    await session.execute(delete(RawField).where(RawField.job_id == job_id))
    for index, field_name in enumerate(field_names):
        session.add(RawField(job_id=job_id, raw_name=field_name, position_index=index))
