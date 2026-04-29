from app import create_app

app = create_app()

if __name__ == '__main__':
    print("Запуск сервера MERCATOR...")
    print("Сервер будет доступен по адресу: http://127.0.0.1:5006")
    print("Нажмите CTRL+C для остановки сервера")
    app.run(debug=True, port=5006)
