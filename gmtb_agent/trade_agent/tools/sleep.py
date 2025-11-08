import time
from typing import List
from dataclasses import dataclass


@dataclass
class ToolInfo:
    name: str
    description: str
    func: callable


def wait_for_duration(seconds: int) -> str:
    """
    지정된 시간(초) 동안 대기합니다.
    
    Args:
        seconds (int): 대기할 시간(초)
    
    Returns:
        str: 대기 완료 메시지
    """
    try:
        if seconds <= 0:
            return "대기 시간은 0보다 커야 합니다."
        
        if seconds > 300:  # 5분 이상은 너무 길다고 경고
            return f"대기 시간이 너무 깁니다 ({seconds}초). 최대 300초까지만 허용됩니다."
        
        print(f"{seconds}초 대기 중...")
        time.sleep(seconds)
        return f"{seconds}초 대기 완료"
        
    except Exception as e:
        return f"대기 중 오류 발생: {str(e)}"


def get_sleep_tools() -> List[ToolInfo]:
    """
    대기 관련 도구들을 반환합니다.
    
    Returns:
        List[ToolInfo]: 대기 도구 리스트
    """
    return [
        ToolInfo(
            name="wait_for_duration",
            description="지정된 시간(초) 동안 대기합니다. 거래 후 상태 확인을 위해 사용됩니다.",
            func=wait_for_duration
        )
    ]


if __name__ == "__main__":
    # 테스트
    tools = get_sleep_tools()
    print("Sleep 도구들:")
    for tool in tools:
        print(f"- {tool.name}: {tool.description}")
    
    # 테스트 실행
    print("\n테스트 실행:")
    result = wait_for_duration(2)
    print(f"결과: {result}")
