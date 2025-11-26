FROM gcc:latest

# создаём несистемного пользователя
ARG UNAME=sandbox
ARG UID=1000
RUN useradd -m -u ${UID} -s /bin/bash ${UNAME} || true

# рабочая папка для запуска
WORKDIR /app

# устанавливаем Python для запуска run_tests.py
RUN apt-get update && apt-get install -y python3 && rm -rf /var/lib/apt/lists/*

# копируем тест-раннер внутрь образа
COPY ../run_tests.py /usr/local/bin/run_tests.py
RUN chmod +x /usr/local/bin/run_tests.py

# запускаем под несистемным пользователем
USER sandbox

ENTRYPOINT ["python3", "/usr/local/bin/run_tests.py"]
