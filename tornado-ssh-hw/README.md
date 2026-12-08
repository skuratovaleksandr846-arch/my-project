# Tornado SSH

Сборка:

docker build -t tornado-ssh .

Запуск:

docker run -d --name tornado-ssh -p 8888:8888 -p 2222:22 tornado-ssh

Проверка сайта:

curl http://localhost:8888/

Ожидаемый ответ: Hello, world

Вход по ключу:

ssh -p 2222 dev@localhost

Приватный ключ в эту папку не класть и в git не добавлять.
