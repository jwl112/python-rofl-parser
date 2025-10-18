import json
from pathlib import Path
from typing import Optional, Union

# 같은 패키지 내의 data_models에서 데이터 구조 import
from .data_models import MockRoflJson, RoflJson

class RoflParser:
    """
    .rofl 파일 경로를 받아 파싱을 수행하는 메인 클래스.
    """
    
    def __init__(self):
        """파서 초기화"""
        self._rofl_string: str = ""
        self._rofl_json: Optional[RoflJson] = None

    def _read_rofl_file(self, file_path: Union[str, Path]) -> bytes:
        """[내부 함수] 파일을 바이너리로 읽어 bytes 객체로 반환합니다."""
        try:
            with open(file_path, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Error: Can't open file at {file_path}")
            raise
        except IOError as e:
            print(f"Error: Can't read file at {file_path}: {e}")
            raise

    def _parse_bytes_to_string(self, buf: bytes) -> bool:
        """[내부 함수] 바이너리 데이터에서 JSON 문자열 부분을 찾아냅니다."""
        start_bytes = b'{"gameLength"'
        # [수정] JSON 메타데이터가 끝나는 특정 시퀀스를 찾습니다.
        # 이 순서는 "statsJson"의 문자열 값(["..."])이 끝나고
        # 전체 JSON 객체({ ... })가 끝나는 지점입니다.
        end_bytes = b'"}]"}'
        
        try:
            start_pos = buf.find(start_bytes)
            if start_pos == -1:
                raise ValueError("Can't find start position (b'{\"gameLength\"')")
            
            # [수정] 시작 지점 *이후*에서 end_bytes를 찾습니다. (rfind 대신 find 사용)
            end_pos = buf.find(end_bytes, start_pos)
            if end_pos == -1:
                raise ValueError(f"Can't find end position ({end_bytes!r})")

            # 시작부터 끝 마커의 마지막까지 정확하게 잘라냅니다.
            json_slice = buf[start_pos : end_pos + len(end_bytes)]
            
            # --- [디버깅 코드] ---
            # 파서가 추출한 내용이 무엇인지 직접 눈으로 확인합니다.
            print("\n--- [DEBUG] Extracted Slice (first 300 chars) ---")
            print(json_slice[:300].decode('utf-8', errors='ignore'))
            print("--- [DEBUG] Extracted Slice (last 300 chars) ---")
            print(json_slice[-300:].decode('utf-8', errors='ignore'))
            print("----------------------------------------------------")
            # ---------------------------

            self._rofl_string = json_slice.decode('utf-8')
            return True
        except Exception as e:
            print(f"Error parsing rofl bytes to string: {e}")
            return False

    def parse_rofl_file(self, file_path: Union[str, Path]) -> Optional[RoflJson]:
        """
        (핵심 공개 함수)
        .rofl 파일 경로를 받아 파싱을 수행하고, 성공 시 RoflJson 객체를 반환합니다.
        """
        try:
            file_bytes = self._read_rofl_file(file_path)
            if not self._parse_bytes_to_string(file_bytes):
                return None

            # --- [디버깅 코드] ---
            # JSON 파싱 오류를 더 자세하게 추적합니다.
            try:
                mock_data_dict = json.loads(self._rofl_string)
            except json.JSONDecodeError as e:
                print(f"❌ 심각한 오류: 추출된 텍스트가 올바른 JSON 형식이 아닙니다.")
                print(f"   오류 상세 정보: {e}")
                # 오류가 발생한 위치 근처의 텍스트를 보여줍니다.
                error_context = self._rofl_string[max(0, e.pos-40):e.pos+40]
                print(f"   오류 발생 지점(문자 {e.pos}) 근처 내용:\n...{error_context}...")
                return None
            # ---------------------------

            mock_rofl_json = MockRoflJson(**mock_data_dict)
            stats_json_data = mock_rofl_json.parse_stats_json()
            if not stats_json_data:
                 print("Parsing aborted due to unsupported version or error in statsJson.")
                 return None
            self._rofl_json = RoflJson(
                gameLength=mock_rofl_json.gameLength,
                gameVersion=mock_rofl_json.gameVersion,
                lastGameChunkId=mock_rofl_json.lastGameChunkId,
                lastKeyFrameId=mock_rofl_json.lastKeyFrameId,
                statsJson=stats_json_data
            )
            return self._rofl_json
        except Exception as e:
            print(f"Failed to parse rofl file '{file_path}': {e}")
            return None

