#!/usr/bin/env python3
"""
서버 실행 스크립트
"""

import sys
import os
import logging
import time


def main():
    print("🚀 AI Server 시작 중...")
    print("=" * 50)
    
    try:
        print("DEBUGGING")

        import time, importlib.util, faulthandler, threading
        faulthandler.dump_traceback_later(15, repeat=True)  # 15초마다 모든 스레드 스택 덤프

        spec = importlib.util.find_spec("ai_engine.server")
        print("SPEC =", spec)
        if spec is not None:
            print("ORIGIN =", getattr(spec, "origin", None))
            print("SEARCH_PATHS =", list(getattr(spec, "submodule_search_locations", []) or []))
        
    except KeyboardInterrupt:
        print("\n🛑 서버 종료됨")
    except Exception as e:
        print(f"\n❌ 서버 시작 실패: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        print("\n💤 에러 발생으로 컨테이너를 sleep 상태로 유지합니다...")
        print("   로그 확인: docker-compose logs prediction-server")
        print("   컨테이너 종료: docker-compose stop prediction-server")
        
        # 컨테이너 유지
        import time
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            sys.exit(0)

if __name__ == "__main__":
    main()
