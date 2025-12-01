# Testing and Evaluation

## 요약

이 문서는 memory-enabled agent의 테스트와 평가 방법을 설명합니다.
평가는 다층적 프로세스로, agent가 올바른 것을 기억하는지(quality), 필요할 때 그 memories를 찾을 수 있는지(retrieval), 그리고 그 memories를 사용하는 것이 실제로 목표 달성에 도움이 되는지(task success)를 검증해야 합니다.
Memory generation quality metrics는 Precision, Recall, F1-Score를 사용하여 memories 자체의 내용을 평가합니다.
Memory retrieval performance metrics는 Recall@K와 Latency를 측정하여 적절한 시점에 올바른 memory를 찾는 능력을 평가합니다.
End-to-End task success metrics는 LLM "judge"를 사용하여 memory가 실제로 agent의 성능 향상에 도움이 되는지 최종적으로 평가합니다.
평가는 일회성 이벤트가 아니라 지속적인 개선을 위한 엔진이며, baseline 설정, 실패 분석, 시스템 튜닝, 재평가의 반복적 프로세스를 포함합니다.
프로덕션 준비를 위해서는 quality뿐만 아니라 performance(지연 시간, 확장성, 처리량)도 중요합니다.

---

이제 memory-enabled agent가 있으므로, 포괄적인 quality 및 evaluation 테스트를 통해 memory-enabled agent의 동작을 검증해야 합니다.
Agent의 memory를 평가하는 것은 다층적 프로세스입니다.
평가는 agent가 올바른 것을 기억하는지(quality), 필요할 때 그 memories를 찾을 수 있는지(retrieval), 그리고 그 memories를 사용하는 것이 실제로 목표 달성에 도움이 되는지(task success)를 검증해야 합니다.
학계는 재현 가능한 벤치마크에 초점을 맞추는 반면, 산업 평가는 memory가 프로덕션 agent의 성능과 사용성에 직접적으로 어떤 영향을 미치는지에 중점을 둡니다.

Memory generation quality metrics는 memories 자체의 내용을 평가하여 "Agent가 올바른 것을 기억하고 있는가?"라는 질문에 답합니다.
이것은 일반적으로 agent가 생성한 memories를 수동으로 생성된 이상적인 memories의 "golden set"과 비교하여 측정합니다.

• Precision: Agent가 생성한 모든 memories 중에서 정확하고 관련 있는 비율은 얼마인가? 높은 precision은 관련 없는 노이즈로 지식 기반을 오염시키는 "over-eager" memory 시스템에 대한 보호 장치입니다.
• Recall: 소스에서 기억해야 할 모든 관련 사실 중에서 캡처한 비율은 얼마인가? 높은 recall은 agent가 중요한 정보를 놓치지 않도록 보장합니다.
• F1-Score: Precision과 recall의 조화 평균으로, 품질의 단일하고 균형 잡힌 측정을 제공합니다.

Memory retrieval performance metrics는 적절한 시점에 올바른 memory를 찾는 agent의 능력을 평가합니다.

• Recall@K: Memory가 필요할 때, 상위 'K'개의 검색된 결과 내에서 올바른 것이 발견되는가? 이것은 retrieval 시스템의 정확도의 주요 측정입니다.
• Latency: Retrieval은 agent 응답의 "hot path"에 있습니다.
전체 retrieval 프로세스는 사용자 경험을 저하시키지 않기 위해 엄격한 latency budget(예: 200ms 미만) 내에서 실행되어야 합니다.

End-to-End task success metrics는 궁극적인 테스트로, "Memory가 실제로 agent가 작업을 더 잘 수행하는 데 도움이 되는가?"라는 질문에 답합니다.
이것은 memory를 사용하여 downstream tasks에서 agent의 성능을 평가하여 측정하며, 종종 LLM "judge"가 agent의 최종 출력을 golden answer와 비교합니다.
Judge는 agent의 답변이 정확한지 결정하여 memory 시스템이 최종 결과에 얼마나 잘 기여했는지를 효과적으로 측정합니다.

평가는 일회성 이벤트가 아닙니다.
이것은 지속적인 개선을 위한 엔진입니다.
위의 metrics는 약점을 식별하고 시간이 지남에 따라 memory 시스템을 체계적으로 향상시키는 데 필요한 데이터를 제공합니다.
이 반복적 프로세스는 baseline 설정, 실패 분석, 시스템 튜닝(예: prompts 정제, retrieval 알고리즘 조정), 변경 사항의 영향을 측정하기 위한 재평가를 포함합니다.

위의 metrics가 quality에 초점을 맞추는 동안, 프로덕션 준비는 performance에도 의존합니다.
각 평가 영역에 대해, 기본 알고리즘의 지연 시간과 부하 하에서의 확장 능력을 측정하는 것이 중요합니다.
"hot-path"에서 memories를 검색하는 것은 엄격한 초 단위 latency budget을 가질 수 있습니다.
Generation과 consolidation은 종종 비동기적이지만, 사용자 수요를 따라잡기에 충분한 처리량을 가져야 합니다.
궁극적으로, 성공적인 memory 시스템은 실제 사용을 위해 지능적이고 효율적이며 견고해야 합니다.
