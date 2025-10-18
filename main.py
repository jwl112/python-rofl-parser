# main.py

import json
import dataclasses
from pathlib import Path

# rofl_parser_py 패키지에서 RoflParser를 import
try:
    from rofl_parser_py import RoflParser
except ImportError:
    print("Error: 'rofl_parser_py' package not found.")
    print("Please ensure the script is run from the 'python-rofl-parser' root directory.")
    exit(1)


# --- 테스트 설정 ---
# (예: /tests/test_data/ 폴더에 테스트 파일 위치)
TEST_DATA_DIR = Path("tests/test_data")
TEST_REPLAY_FILE = TEST_DATA_DIR / "KR-6363178603.rofl" # (예시 파일 이름)
# --------------------


if __name__ == "__main__":
    
    if not TEST_REPLAY_FILE.exists():
        print(f"❌ 테스트 파일이 없습니다: {TEST_REPLAY_FILE}")
        print("원본 GitHub에서 .rofl 파일을 다운로드하여 위 경로에 넣어주세요.")
    else:
        print(f"▶️ 파싱 시작: {TEST_REPLAY_FILE}...")
        
        parser = RoflParser()
        
        parsed_data = parser.parse_rofl_file(TEST_REPLAY_FILE)
        
        if parsed_data:
            print("\n✅ 파싱 성공!")
            print(f"   게임 버전: {parsed_data.gameVersion}")
            print(f"   게임 길이: {parsed_data.gameLength} 초")
                
            try:
                parsed_dict = dataclasses.asdict(parsed_data)
                output_file = "parsed_output.json"
                
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(parsed_dict, f, indent=4, ensure_ascii=False)
                
                print(f"\n✅ 파싱 결과가 '{output_file}' 파일로 저장되었습니다.")
                
            except Exception as e:
                print(f"\n❌ JSON 파일 저장 중 오류 발생: {e}")
                
        else:
            print("\n❌ 파싱 실패 (지원하지 않는 버전이거나 파일 오류일 수 있습니다).")