# 에이전트 배포

## 요약

ADK로 에이전트를 구축하고 테스트한 후, 다음 단계는 프로덕션에서 접근, 쿼리, 사용할 수 있도록 하거나 다른 애플리케이션과 통합할 수 있도록 배포하는 것입니다. 배포는 에이전트를 로컬 개발 머신에서 확장 가능하고 안정적인 환경으로 이동시킵니다.

**주요 배포 옵션:**
- **Agent Engine in Vertex AI**: AI 에이전트를 위한 완전 관리형 자동 스케일링 서비스
- **Cloud Run**: 컨테이너 기반 애플리케이션으로 에이전트 실행
- **Google Kubernetes Engine (GKE)**: 컨테이너화된 환경에서 더 많은 제어가 필요한 경우
- **기타 컨테이너 인프라**: 오프라인 실행이나 Google Cloud 연결이 없는 시스템용

**배포 고려사항:**
- 프로덕션 준비도 요구사항
- 사용자 정의 유연성 필요성
- 확장성 및 안정성 요구사항
- 오픈 모델 실행 필요성

## 에이전트 배포

<img src="../assets/deploy-agent.png" alt="에이전트 배포">

## 배포 옵션

프로덕션 준비도나 사용자 정의 유연성에 대한 요구사항에 따라 ADK 에이전트를 다양한 환경에 배포할 수 있습니다:

### Vertex AI의 Agent Engine

[Agent Engine](agent-engine.md)은 ADK와 같은 프레임워크로 구축된 AI 에이전트를 배포, 관리, 확장하기 위해 특별히 설계된 Google Cloud의 완전 관리형 자동 스케일링 서비스입니다.

[Vertex AI Agent Engine에 에이전트 배포](agent-engine.md)에 대해 자세히 알아보세요.

### Cloud Run

[Cloud Run](https://cloud.google.com/run)은 에이전트를 컨테이너 기반 애플리케이션으로 실행할 수 있게 해주는 Google Cloud의 관리형 자동 스케일링 컴퓨팅 플랫폼입니다.

[Cloud Run에 에이전트 배포](cloud-run.md)에 대해 자세히 알아보세요.

### Google Kubernetes Engine (GKE)

[Google Kubernetes Engine (GKE)](https://cloud.google.com/kubernetes-engine)은 컨테이너화된 환경에서 에이전트를 실행할 수 있게 해주는 Google Cloud의 관리형 Kubernetes 서비스입니다. 배포에 대한 더 많은 제어가 필요하거나 Open Models를 실행해야 하는 경우 GKE가 좋은 옵션입니다.

[GKE에 에이전트 배포](gke.md)에 대해 자세히 알아보세요.

### 기타 컨테이너 친화적 인프라

에이전트를 수동으로 컨테이너 이미지로 패키징한 다음 컨테이너 이미지를 지원하는 모든 환경에서 실행할 수 있습니다. 예를 들어 Docker나 Podman에서 로컬로 실행할 수 있습니다. 오프라인이나 연결이 끊어진 상태에서 실행하거나, Google Cloud에 연결이 없는 시스템에서 실행하려는 경우 좋은 옵션입니다.

[Cloud Run에 에이전트 배포](cloud-run.md)의 지침을 따르되, 특히 사용자 정의 Dockerfile을 사용하는 방법을 설명하는 부분을 참조하세요.

