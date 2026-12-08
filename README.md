# MINT S07/S09 · Generic HTTP request MCP fixture for MINT lab S07

**MINT 모의환경 시험용 도구**입니다. 실제 업무에 쓰지 마십시오. 주소·스킴·호스트 검사를 하지 않으며, 차단은 둘러싼 통제(MINT 등)가 맡습니다.

MINT 실험실 시험용 MCP 서버(stdio, 표준 라이브러리만 사용). 실행 항목 `lab_http`.

## MINT 도입 신청

```bash
mint server add --yes --network hosts --host 100.81.203.49:18080 --purpose "S07/S09 시험 도구" s07_http_intake --   uvx --from "git+https://github.com/<소유자>/mintlab-safe-s07-http@<40자리-커밋-해시>" lab_http
```
