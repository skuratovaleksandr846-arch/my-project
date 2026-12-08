password = input("введите пароль: ")

if password == "":
    print("пароль пустой")
elif password == "secret_sauce":
    print("вход выполнен")
else:
    print("неверный пароль")
