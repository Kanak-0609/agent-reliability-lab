from pydantic import BaseModel, Field


class TestCase(BaseModel):
    id: str
    input: str
    expected: str | None = None
    category: str = "general"
    allowed_tools: list[str] = Field(default_factory=list)


class TestSuite(BaseModel):
    name: str
    version: str = "1.0"
    cases: list[TestCase]
