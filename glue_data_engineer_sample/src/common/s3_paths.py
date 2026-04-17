from dataclasses import dataclass


@dataclass(frozen=True)
class S3Paths:
    bucket: str
    prefix: str

    def uri(self, *parts: str) -> str:
        suffix = "/".join(p.strip("/") for p in parts if p)
        base = f"s3://{self.bucket}/{self.prefix.strip('/')}"
        return f"{base}/{suffix}" if suffix else base
