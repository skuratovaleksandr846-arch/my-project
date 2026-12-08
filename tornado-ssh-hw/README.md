docker build -t tornado-ssh .

docker run -d --name tornado-ssh -p 8888:8888 -p 2222:22 tornado-ssh

curl http://localhost:8888/

ssh -p 2222 dev@localhost
