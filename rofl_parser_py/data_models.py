# rofl_parser_py/data_models.py

import json
from dataclasses import dataclass
from typing import Any, List, Dict

# --- v13 파싱 로직을 이 파일에 직접 포함 ---

def _parse_v13_stats(stats_json_string: str) -> List[Dict[str, Any]]:
    """
    v13.x 버전의 statsJson 문자열을 파싱하는 내부 함수.
    (이전의 player_parser_v13.py의 내용)
    """
    print("--- Using Internal Player Parser v13 ---")
    try:
        # TODO: v13 버전에 특화된 실제 파싱 로직을 여기에 구현합니다.
        # 지금은 단순 json.loads()를 사용합니다.
        return json.loads(stats_json_string)
    except json.JSONDecodeError as e:
        print(f"Error in v13 parser: {e}")
        return []

# ----------------------------------------

@dataclass
class RoflJson:
    """
    최종 파싱된 데이터를 담는 데이터 모델.
    """
    gameLength: int
    gameVersion: str
    lastGameChunkId: int
    lastKeyFrameId: int
    statsJson: List[Dict[str, Any]]

@dataclass
class MockRoflJson:
    """
    1차 파싱(메타데이터)을 담는 임시 데이터 모델.
    """
    gameLength: int
    gameVersion: str
    lastGameChunkId: int
    lastKeyFrameId: int
    statsJson: str
    
    def parse_stats_json(self) -> List[Dict[str, Any]]:
        """
        statsJson 문자열을 파싱합니다.
        """
        print(f"Parsing statsJson for game version: {self.gameVersion}...")

        # v13.x 버전인지 확인합니다.
        if self.gameVersion.startswith("13."):
            # v13 파서(이 파일 내의 _parse_v13_stats 함수)를 직접 호출합니다.
            return _parse_v13_stats(self.statsJson)
        
        # 지원하지 않는 버전일 경우 경고 메시지를 출력하고 빈 리스트를 반환합니다.
        else:
            print(f"❌ Error: Unsupported game version '{self.gameVersion}'.")
            print("This parser only supports v13.x replays.")
            return []