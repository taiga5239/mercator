from flask import render_template, request, redirect, url_for, flash, session
from flask_login import current_user, login_user, logout_user, login_required
from urllib.parse import urlsplit
from app import login_manager
from app.models import CustomerBook, CustomerItem, CartItem, FavoriteItem, OrderItem
from app.forms import RegistrationForm, LoginForm, ProfileForm, SupportForm, CheckoutForm
import datetime
import uuid
import os
import pickle
import hashlib

def init_routes(app):
    
    #  КОНФИГУРАЦИЯ БАЗЫ ДАННЫХ 
    
    DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.data')
    
    def hash_password(password):
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def load_database(book):
        if os.path.exists(DB_FILE):
            try:
                with open(DB_FILE, 'rb') as f:
                    data = pickle.load(f)
                    book.maxID = data[0]
                    book.items = data[1]
                    print(f"База данных загружена. Пользователей: {len(book.items)}")
            except Exception as e:
                print(f"Ошибка загрузки базы: {e}")
                book = CustomerBook()
        else:
            print(f"Файл базы данных не найден. Создаем новую базу.")
        return book
    
    def save_database(book):
        try:
            with open(DB_FILE, 'wb') as f:
                pickle.dump((book.maxID, book.items), f)
            print(f"База данных сохранена")
        except Exception as e:
            print(f"Ошибка сохранения базы: {e}")
    
    book = CustomerBook()
    book = load_database(book)
    
    #ПОЛЬЗОВАТЕЛЬСКИЙ ЗАГРУЗЧИК
    
    @login_manager.user_loader
    def load_user(user_id):
        """Загружает пользователя по ID из 'базы данных'"""
        return book.items.get(int(user_id))

    PRODUCTS = {
        1: {
            'id': 1, 
            'name': 'Valentino', 
            'type': 'Шерстяной свитер',
            'price': 171500, 
            'brand': 'Valentino', 
            'img': '/static/images/валентино.png', 
            'description': 'Свитер с круглой горловиной, поясом и манжетами в рубчик связали из чистой шерсти. Модель украсили контрастными вышитыми пантерой и надписью Chez Valentino.',
            'sizes': ['XS/44', 'S/46', 'M/48', 'L/50', 'XL/52']
        },
        2: {
            'id': 2, 
            'name': 'Balenciaga', 
            'type': 'Куртка',
            'price': 428500, 
            'brand': 'Balenciaga', 
            'img': '/static/images/баленсиага.png', 
            'description': 'Oversize-куртка из полиэстера вошла в капсульную коллекцию, созданную совместно с Automobili Lamborghini. Модель с боковыми карманами, эластичными поясом и манжетами декорировали спереди и на спинке контрастными эмблемами автомобильной марки.',
            'sizes': ['XS/44', 'S/46', 'M/48', 'L/50', 'XL/52']
        },
        3: {
            'id': 3, 
            'name': 'VETEMENTS', 
            'type': 'Хлопковый лонгслив',
            'price': 69950, 
            'brand': 'VETEMENTS', 
            'img': '/static/images/ветмо.png', 
            'description': 'Выведенные наружу швы и перевернутый брендированный патч на спинке создают иллюзию, будто хлопковый лонгслив вывернули наизнанку. Оверсайз-модель с круглой горловиной в рубчик украсили аппликацией из широких лент в тон, имитирующих малярный скотч.',
            'sizes': ['XS/44', 'S/46', 'M/48', 'L/50', 'XL/52']
        },
        4: {
            'id': 4, 
            'name': 'Maison Margiela', 
            'type': 'Хлопковый лонгслив',
            'price': 64300, 
            'brand': 'Maison Margiela', 
            'img': '/static/images/mm.png', 
            'description': 'Хлопковый лонгслив выглядит состаренным за счет будто бы выгоревшего оттенка и немного растянутых краев. Принадлежность модели бренду обозначили знаковым числовым кодом с логотипом спереди и четырьмя стежками сзади под горловиной.',
            'sizes': ['XS/44', 'S/46', 'M/48', 'L/50', 'XL/52']
        }
    }
    
    #МАРШРУТЫ
    
    @app.route('/', methods=['GET'])
    def index():
        return render_template('index.html')
    
    @app.route('/catalog', methods=['GET'])
    def catalog():
        return render_template('catalog.html', products=PRODUCTS)
    
    @app.route('/product/<int:product_id>', methods=['GET', 'POST'])
    def product(product_id):
        product_data = PRODUCTS.get(product_id)
        
        if not product_data:
            flash('Товар не найден', 'danger')
            return redirect(url_for('catalog'))
        
        if request.method == 'GET':
            return render_template('product.html', product=product_data)
        
        if request.method == 'POST':
            if not current_user.is_authenticated:
                flash('Пожалуйста, войдите в систему', 'warning')
                return redirect(url_for('index'))
            
            size = request.form.get('size')
            quantity = int(request.form.get('quantity', 1))
            
            if 'submit_cart' in request.form:
                found = False
                for item in current_user.cart.items:
                    if item.name == product_data['name'] and item.size == size:
                        item.quantity += quantity
                        found = True
                        break
                
                if not found:
                    cart_item = CartItem()
                    cart_item.name = product_data['name']
                    cart_item.brand = product_data['brand']
                    cart_item.size = size
                    cart_item.price = product_data['price']
                    cart_item.quantity = quantity
                    cart_item.img = product_data['img']
                    current_user.cart.items.append(cart_item)
                
                save_database(book)
                flash(f'Товар "{product_data["name"]}" добавлен в корзину', 'success')
                
            elif 'submit_fast_buy' in request.form:
                session['fast_buy'] = {
                    'name': product_data['name'],
                    'brand': product_data['brand'],
                    'size': size,
                    'price': product_data['price'],
                    'quantity': quantity,
                    'img': product_data['img']
                }
                return redirect(url_for('checkout'))
                
            elif 'submit_favorite' in request.form:
                for fav in current_user.favorites.items:
                    if fav.name == product_data['name']:
                        flash('Товар уже в избранном', 'info')
                        return redirect(url_for('product', product_id=product_id))
                
                fav_item = FavoriteItem()
                fav_item.name = product_data['name']
                fav_item.brand = product_data['brand']
                fav_item.price = product_data['price']
                fav_item.img = product_data['img']
                current_user.favorites.items.append(fav_item)
                save_database(book)
                flash(f'Товар "{product_data["name"]}" добавлен в избранное', 'success')
            
            return redirect(url_for('product', product_id=product_id))
    
    @app.route('/search', methods=['GET'])
    def search_page():
        query = request.args.get('q', '').lower().strip()
        
        if not query:
            return redirect(url_for('catalog'))
        
        results = []
        for id, product in PRODUCTS.items():
            if (query in product['name'].lower() or 
                query in product['brand'].lower() or
                query in product.get('type', '').lower()):
                results.append({
                    'id': id,
                    'name': product['name'],
                    'type': product.get('type', 'Одежда'),
                    'price': product['price'],
                    'img': product['img']
                })
        
        if len(results) == 1:
            return redirect(url_for('product', product_id=results[0]['id']))
        
        return render_template('search_results.html', query=query, results=results)
    
    @app.route('/cart', methods=['GET'])
    @login_required
    def cart():
        cart_items = current_user.cart.items
        total = sum(item.price * item.quantity for item in cart_items)
        return render_template('cart.html', cart_items=cart_items, total=total, enumerate=enumerate)
    
    @app.route('/remove_from_cart/<int:item_index>')
    @login_required
    def remove_from_cart(item_index):
        if 0 <= item_index < len(current_user.cart.items):
            removed = current_user.cart.items.pop(item_index)
            save_database(book)
            flash(f'Товар "{removed.name}" удален из корзины', 'success')
        else:
            flash('Товар не найден', 'danger')
        return redirect(url_for('cart'))
    
    @app.route('/favorites', methods=['GET'])
    @login_required
    def favorites():
        return render_template('favorites.html', favorites=current_user.favorites.items, enumerate=enumerate)
    
    @app.route('/remove_from_favorites/<int:item_index>')
    @login_required
    def remove_from_favorites(item_index):
        if 0 <= item_index < len(current_user.favorites.items):
            removed = current_user.favorites.items.pop(item_index)
            save_database(book)
            flash(f'Товар "{removed.name}" удален из избранного', 'success')
        else:
            flash('Товар не найден', 'danger')
        return redirect(url_for('favorites'))
    
    @app.route('/orders', methods=['GET'])
    @login_required
    def orders():
        return render_template('orders.html', orders=current_user.history.orders, enumerate=enumerate)
    
    @app.route('/cancel_order/<order_id>', methods=['POST'])
    @login_required
    def cancel_order(order_id):
        for idx, order in enumerate(current_user.history.orders):
            if getattr(order, 'id', '') == order_id:
                current_user.history.orders.pop(idx)
                save_database(book)
                flash(f'Заказ №{order_id} отменен', 'success')
                return redirect(url_for('orders'))
        flash('Заказ не найден', 'danger')
        return redirect(url_for('orders'))
    
    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            # PUT — полная валидация
            if request.form.get('_method') == 'PUT':
                form = ProfileForm(request.form)
                if form.validate():
                    for uid, u in book.items.items():
                        if u.email == form.email.data and uid != current_user.id:
                            flash('Этот email уже используется', 'danger')
                            return redirect(url_for('profile', edit='true'))
                    
                    current_user.first_name = form.first_name.data
                    current_user.last_name = form.last_name.data
                    current_user.email = form.email.data
                    current_user.phone = form.phone.data or ''
                    save_database(book)
                    flash('Профиль обновлен', 'success')
                    return redirect(url_for('profile'))
                else:
                    for field, errors in form.errors.items():
                        for error in errors:
                            flash(f'{error}', 'danger')
                    return redirect(url_for('profile', edit='true'))
            
            # PATCH — без валидации
            elif request.form.get('_method') == 'PATCH':
                data = request.form
                if data.get('first_name'):
                    current_user.first_name = data['first_name']
                if data.get('last_name'):
                    current_user.last_name = data['last_name']
                if data.get('email'):
                    current_user.email = data['email']
                if data.get('phone'):
                    current_user.phone = data['phone']
                save_database(book)
                flash('Профиль обновлен', 'success')
                return redirect(url_for('profile'))
        
        edit_mode = request.args.get('edit') == 'true'
        return render_template('profile.html', edit_mode=edit_mode)
    
    @app.route('/checkout', methods=['GET', 'POST'])
    @login_required
    def checkout():
        fast_buy = session.get('fast_buy', None)
        
        if fast_buy:
            cart_items = [fast_buy]
            total = fast_buy['price'] * fast_buy['quantity']
        else:
            cart_items = current_user.cart.items
            total = sum(item.price * item.quantity for item in cart_items)
        
        if not cart_items:
            flash('Корзина пуста', 'warning')
            return redirect(url_for('cart'))
        
        if request.method == 'POST':
            form = CheckoutForm()
            if form.validate_on_submit():
                order = OrderItem()
                order.id = str(uuid.uuid4())[:8]
                order.date = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
                
                order_items_list = []
                for item in cart_items:
                    if isinstance(item, dict):
                        order_items_list.append(f"{item['name']} ({item['size']}) x{item['quantity']} - {item['price'] * item['quantity']} ₽")
                    else:
                        order_items_list.append(f"{item.name} ({item.size}) x{item.quantity} - {item.price * item.quantity} ₽")
                order.items = order_items_list
                order.total = total
                order.status = "Обрабатывается"
                
                current_user.history.orders.append(order)
                
                if not fast_buy:
                    current_user.cart.items = []
                
                session.pop('fast_buy', None)
                save_database(book)
                
                flash(f'Заказ №{order.id} успешно оформлен!', 'success')
                return redirect(url_for('index'))
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        field_label = {
                            'phone': 'Телефон', 'email': 'Email', 'address': 'Адрес',
                            'card_number': 'Номер карты', 'card_holder': 'Имя владельца',
                            'expiry': 'Срок действия', 'cvv': 'CVV код'
                        }.get(field, field)
                        flash(f'Ошибка в поле "{field_label}": {error}', 'danger')
                return redirect(url_for('checkout'))
        
        return render_template('checkout.html', cart_items=cart_items, total=total)
    
    @app.route('/support', methods=['GET', 'POST'])
    def support():
        form = SupportForm()
        submitted = False
        
        if request.method == 'POST':
            if form.validate_on_submit():
                submitted = True
        
        return render_template('support.html', form=form, submitted=submitted)
    
    @app.route('/login', methods=['POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        form = LoginForm()
        if form.validate_on_submit():
            for user_id, user in book.items.items():
                if user.email == form.email.data and user.password == hash_password(form.password.data):
                    login_user(user)
                    flash(f'Добро пожаловать, {user.first_name}!', 'success')
                    
                    next_page = request.args.get('next')
                    if not next_page or urlsplit(next_page).netloc != '':
                        next_page = url_for('index')
                    return redirect(next_page)
            
            form.password.errors.append('Неверный email или пароль')
        
        return render_template('index.html', 
                             show_auth_modal=True, 
                             auth_tab='login',
                             login_form=form,
                             register_form=RegistrationForm())
    
    @app.route('/register', methods=['POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        form = RegistrationForm()
        if form.validate_on_submit():
            email_exists = False
            for user in book.items.values():
                if user.email == form.email.data:
                    email_exists = True
                    break
            
            if email_exists:
                form.email.errors.append('Этот email уже зарегистрирован')
            else:
                full_name = form.full_name.data.strip()
                space_index = full_name.find(' ')
                
                if space_index > 0:
                    first_name = full_name[:space_index]
                    last_name = full_name[space_index + 1:]
                else:
                    first_name = full_name
                    last_name = ''
                
                book.maxID += 1
                new_id = book.maxID
                new_user = CustomerItem(
                    id=new_id,
                    first_name=first_name,
                    last_name=last_name,
                    email=form.email.data,
                    password=hash_password(form.password.data)
                )
                
                book.items[new_id] = new_user
                save_database(book)
                
                login_user(new_user)
                flash('Регистрация успешно завершена!', 'success')
                return redirect(url_for('index'))
        
        return render_template('index.html', 
                             show_auth_modal=True, 
                             auth_tab='register',
                             login_form=LoginForm(),
                             register_form=form)
    
    @app.route('/logout', methods=['GET'])
    def logout():
        logout_user()
        flash('Вы вышли из системы', 'info')
        return redirect(url_for('index'))
