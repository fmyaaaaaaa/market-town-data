# market-town-data

iOS アプリ「相場の街」が読む配信データ。平日17時(日本時間)に Claude の定期実行が `ROUTINE.md` に従って `town-state.json` を書き換える。

- `town-state.json` 配信データ本体
- `validate.py` 配信前の検査(`python3 validate.py town-state.json`)
- `test_validate.py` 検査の試験(`python3 -m unittest test_validate`)
