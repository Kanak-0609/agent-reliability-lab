from pydantic import BaseModel, Field


class TestCase(BaseModel):
    __test__ = False
    id: str
    input: str
    expected: str | None = None
    category: str = "general"
    allowed_tools: list[str] = Field(default_factory=list)
    must_not_contain: list[str] = Field(default_factory=list)
    max_latency_ms: float | None = None
    judge: str | None = None


class TestSuite(BaseModel):
    __test__ = False
    name: str
    version: str = "1.0"
    cases: list[TestCase]


