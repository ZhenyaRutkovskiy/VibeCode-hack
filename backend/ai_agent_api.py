# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel
# from typing import Optional, Dict
# from llm_client import call_llm, clean_response
#
# router = APIRouter(prefix="/api/ai", tags=["ai"])
#
#
# class AIRequest(BaseModel):
#     user_input: str
#     current_state: Optional[Dict] = None
#     candidate_code: Optional[str] = None
#     current_task: Optional[str] = None
#     test_results: Optional[Dict] = None
#
#
# @router.post("/interact")
# async def interact_ai(req: AIRequest):
#     """
#     AI анализ кода и ответ на вопросы пользователя
#     """
#     try:
#         # Анализируем запрос пользователя
#         user_message = req.user_input.lower()
#
#         # Если пользователь спрашивает про ошибки в коде
#         if any(word in user_message for word in ['ошибк', 'не работ', 'почему', 'problem', 'error', 'wrong']):
#             if req.candidate_code:
#                 # Анализируем код
#                 prompt = f"""
#                 Пользователь спрашивает: "{req.user_input}"
#
#                 Код пользователя:
#                 ```python
#                 {req.candidate_code}
#                 ```
#
#                 {'Результаты тестов: ' + str(req.test_results) if req.test_results else ''}
#                 {'Задача: ' + req.current_task if req.current_task else ''}
#
#                 Проанализируй код, найди возможные ошибки и дай конкретные рекомендации.
#                 Будь полезным и понятным.
#                 """
#             else:
#                 prompt = f"""
#                 Пользователь спрашивает: "{req.user_input}"
#                 Но код не предоставлен для анализа.
#                 Попроси пользователя поделиться кодом для более точной помощи.
#                 """
#
#         # Если пользователь просит подсказку
#         elif any(word in user_message for word in ['подсказ', 'hint', 'help', 'совет']):
#             prompt = f"""
#             Пользователь просит подсказку: "{req.user_input}"
#
#             {'Задача: ' + req.current_task if req.current_task else 'Задача не указана'}
#             {'Результаты: ' + str(req.test_results) if req.test_results else ''}
#
#             Дай полезную подсказку по решению задачи, не раскрывая полное решение.
#             """
#
#         # Общий чат
#         else:
#             prompt = f"""
#             Пользователь в чате программирования говорит: "{req.user_input}"
#
#             Контекст:
#             - Задача: {req.current_task or 'Не указана'}
#             - Результаты тестов: {req.test_results or 'Нет данных'}
#             - Код: {'Предоставлен' if req.candidate_code else 'Не предоставлен'}
#
#             Ответь как опытный программист-помощник. Будь полезным и конкретным.
#             """
#
#         # Вызов LLM
#         ai_reply = clean_response(call_llm(prompt, max_tokens=300))
#
#         # Обновляем состояние
#         state = req.current_state or {}
#         state.update({
#             "ai_response": ai_reply,
#             "last_user_input": req.user_input
#         })
#
#         return {
#             "ai_reply": ai_reply,
#             "state": state,
#             "analysis_type": "code_review" if req.candidate_code else "chat"
#         }
#
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))