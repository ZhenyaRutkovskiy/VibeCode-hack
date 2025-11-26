FROM python:3.11-slim

# создаём несистемного пользователя
ARG UNAME=sandbox
ARG UID=1000
RUN useradd -m -u ${UID} -s /bin/bash ${UNAME} || true

# рабочая папка для запуска
WORKDIR /app

# копируем тест-раннер внутрь образа
COPY ../run_tests.py /usr/local/bin/run_tests.py
RUN chmod +x /usr/local/bin/run_tests.py

# запускаем под несистемным пользователем
USER sandbox

ENTRYPOINT ["/usr/local/bin/run_tests.py"]
