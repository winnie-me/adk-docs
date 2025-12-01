    # artifact가 types.Part로 표현될 수 있는 방법의 예시
    import google.genai.types as types

    # 'image_bytes'가 PNG 이미지의 바이너리 데이터를 포함한다고 가정
    image_bytes = b'\x89PNG\r\n\x1a\n...' # 실제 이미지 바이트의 플레이스홀더

    image_artifact = types.Part(
        inline_data=types.Blob(
            mime_type="image/png",
            data=image_bytes
        )
    )

    # 편의 생성자도 사용할 수 있습니다:
    # image_artifact_alt = types.Part.from_bytes(data=image_bytes, mime_type="image/png")

    print(f"Artifact MIME Type: {image_artifact.inline_data.mime_type}")
    print(f"Artifact Data (first 10 bytes): {image_artifact.inline_data.data[:10]}...")
############################################################
    from google.adk.runners import Runner
    from google.adk.artifacts import InMemoryArtifactService # 또는 GcsArtifactService
    from google.adk.agents import LlmAgent # 모든 agent
    from google.adk.sessions import InMemorySessionService

    # 예시: Artifact Service로 Runner 구성
    my_agent = LlmAgent(name="artifact_user_agent", model="gemini-2.0-flash")
    artifact_service = InMemoryArtifactService() # 구현체 선택
    session_service = InMemorySessionService()

    runner = Runner(
        agent=my_agent,
        app_name="my_artifact_app",
        session_service=session_service,
        artifact_service=artifact_service # 여기에 서비스 인스턴스 제공
    )
    # 이제 이 runner가 관리하는 실행 내의 컨텍스트들이 artifact 메서드들을 사용할 수 있습니다
############################################################
    import google.genai.types as types

    # 예시: 원시 바이트에서 artifact Part 생성
    pdf_bytes = b'%PDF-1.4...' # 원시 PDF 데이터
    pdf_mime_type = "application/pdf"

    # 생성자 사용
    pdf_artifact_py = types.Part(
        inline_data=types.Blob(data=pdf_bytes, mime_type=pdf_mime_type)
    )

    # 편의 클래스 메서드 사용 (동등함)
    pdf_artifact_alt_py = types.Part.from_bytes(data=pdf_bytes, mime_type=pdf_mime_type)

    print(f"Created Python artifact with MIME type: {pdf_artifact_py.inline_data.mime_type}")
############################################################
        import google.genai.types as types
        from google.adk.agents.callback_context import CallbackContext # 또는 ToolContext

        async def save_generated_report_py(context: CallbackContext, report_bytes: bytes):
            """생성된 PDF 보고서 바이트를 artifact로 저장합니다."""
            report_artifact = types.Part.from_data(
                data=report_bytes,
                mime_type="application/pdf"
            )
            filename = "generated_report.pdf"

            try:
                version = await context.save_artifact(filename=filename, artifact=report_artifact)
                print(f"Successfully saved Python artifact '{filename}' as version {version}.")
                # 이 콜백 후에 생성된 이벤트는 다음을 포함합니다:
                # event.actions.artifact_delta == {"generated_report.pdf": version}
            except ValueError as e:
                print(f"Error saving Python artifact: {e}. Is ArtifactService configured in Runner?")
            except Exception as e:
                # 잠재적인 저장소 오류 처리 (예: GCS 권한)
                print(f"An unexpected error occurred during Python artifact save: {e}")

        # --- 사용 예시 개념 (Python) ---
        # async def main_py():
        #   callback_context: CallbackContext = ... # 컨텍스트 획득
        #   report_data = b'...' # 이것이 PDF 바이트를 보유한다고 가정
        #   await save_generated_report_py(callback_context, report_data)
############################################################
        import google.genai.types as types
        from google.adk.agents.callback_context import CallbackContext # 또는 ToolContext

        async def process_latest_report_py(context: CallbackContext):
            """최신 보고서 artifact를 로드하고 데이터를 처리합니다."""
            filename = "generated_report.pdf"
            try:
                # 최신 버전 로드
                report_artifact = await context.load_artifact(filename=filename)

                if report_artifact and report_artifact.inline_data:
                    print(f"Successfully loaded latest Python artifact '{filename}'.")
                    print(f"MIME Type: {report_artifact.inline_data.mime_type}")
                    # report_artifact.inline_data.data (bytes) 처리
                    pdf_bytes = report_artifact.inline_data.data
                    print(f"Report size: {len(pdf_bytes)} bytes.")
                    # ... 추가 처리 ...
                else:
                    print(f"Python artifact '{filename}' not found.")

                # 예시: 특정 버전 로드 (버전 0이 존재하는 경우)
                # specific_version_artifact = await context.load_artifact(filename=filename, version=0)
                # if specific_version_artifact:
                #     print(f"Loaded version 0 of '{filename}'.")

            except ValueError as e:
                print(f"Error loading Python artifact: {e}. Is ArtifactService configured?")
            except Exception as e:
                # 잠재적인 저장소 오류 처리
                print(f"An unexpected error occurred during Python artifact load: {e}")

        # --- 사용 예시 개념 (Python) ---
        # async def main_py():
        #   callback_context: CallbackContext = ... # 컨텍스트 획득
        #   await process_latest_report_py(callback_context)
############################################################
        from google.adk.tools.tool_context import ToolContext

        def list_user_files_py(tool_context: ToolContext) -> str:
            """사용자를 위한 사용 가능한 artifacts를 나열하는 도구."""
            try:
                available_files = await tool_context.list_artifacts()
                if not available_files:
                    return "You have no saved artifacts."
                else:
                    # 사용자/LLM을 위해 목록 형식화
                    file_list_str = "\n".join([f"- {fname}" for fname in available_files])
                    return f"Here are your available Python artifacts:\n{file_list_str}"
            except ValueError as e:
                print(f"Error listing Python artifacts: {e}. Is ArtifactService configured?")
                return "Error: Could not list Python artifacts."
            except Exception as e:
                print(f"An unexpected error occurred during Python artifact list: {e}")
                return "Error: An unexpected error occurred while listing Python artifacts."

        # 이 함수는 일반적으로 FunctionTool로 래핑됩니다
        # from google.adk.tools import FunctionTool
        # list_files_tool = FunctionTool(func=list_user_files_py)
############################################################
        from google.adk.artifacts import GcsArtifactService

        # GCS 버킷 이름 지정
        gcs_bucket_name_py = "your-gcs-bucket-for-adk-artifacts" # 실제 버킷 이름으로 교체

        try:
            gcs_service_py = GcsArtifactService(bucket_name=gcs_bucket_name_py)
            print(f"Python GcsArtifactService initialized for bucket: {gcs_bucket_name_py}")
            # 환경에 이 버킷에 접근할 수 있는 자격 증명이 있는지 확인하세요.
            # 예: Application Default Credentials (ADC)를 통해

            # 그런 다음 Runner에 전달
            # runner = Runner(..., artifact_service=gcs_service_py)

        except Exception as e:
            # GCS 클라이언트 초기화 중 잠재적인 오류 포착 (예: 인증 문제)
            print(f"Error initializing Python GcsArtifactService: {e}")
            # 오류를 적절히 처리하세요 - InMemory로 폴백하거나 예외를 발생시킬 수 있습니다
############################################################
############################################################