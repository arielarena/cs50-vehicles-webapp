# Enginity

#### Description:

(ENGLISH)

Hello there!

Enginity is a web application in which the user can buy and/or sell cars. This webpage, in the state that it is right now, should not be used in real life. However, it is a solid foundation for a future upgrade and has the potential to have a real use. The languages which are used in this application are Python, SQL (SQLite3), HTML, CSS, and JavaScript and Jinja inside the HTML files.

Inside the "final_project" folder, there are 3 folders and 3 files which may be considered relevant. Starting with the files, first of all, there is "app.py", which is the main application and essential to get the page up and going. app.py contains all the possible routes that are accessible throughout the page, manages what to load and receive, connects all the page together, connects and handles the database, manages the session, among many other functions which are fundamental for the correct functioning of the page. The routes which are coded in app.py are:

-"/" (accepts GET and POST): If the user is not logged in or did not choose a country, the route renders a page to force the user to select a country before seeing the cars at display. It then shows the cars that are for sale according to the user's country and preferences.

-"/results", (accepts GET and POST): Shows results after using the search bar and accepts filtering via some inputs inside the page.

-"/search", (accepts GET): This route is only accessed when using the search bar before making the search, to display a preview of the results. It is accessed via fetch() in JavaScript.

-"/register", (accepts GET and POST): Shows form for user registration, manages and checks the inputs, and stores the username and the password hash in database.

-"/login", (accepts GET and POST): Shows form for the user to log in and verifies that the information is correct.

-"/logout", (accepts GET): Logs out the user.

-"/account", (accepts GET and POST): Shows information about the user's account and lets the user edit it.

-"/region", (accepts GET): This route is only accessed when editing the user's information inside the /account route, via fetch() in JavaScript, and displays the regions of a country according to the country chosen.

-"/support", (accepts GET and POST): Shows form for support message and stores the message in database.

-"/sell", (accepts GET and POST): Used when selling a vehicle, it renders different HTML files in a certain order in order to make a step-by-step selling process, and uploads the vehicle to database.

-"/about", (accepts GET): Shows information about Enginity.

-"/car", (accepts GET and POST): Shows information about a certain car.

-"/buy", (accepts GET and POST): Shows a confirmation of purchase and uploads the transaction to database.

-"/history", (accepts GET): Shows history of transactions.

Appart from app.py, there is "database.db". This is the database which contains all the information. It has 3 relevant tables:

-"users": (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, username TEXT NOT NULL, hash TEXT NOT NULL, country TEXT, region TEXT DEFAULT 'None', phone_num INTEGER, pref_brand TEXT DEFAULT 'None', pref_transmission TEXT DEFAULT 'None', pref_year_min NUMERIC, pref_year_max NUMERIC, pref_mileage_min INTEGER, pref_mileage_max INTEGER, pref_price_min INTEGER, pref_price_max INTEGER, card INTEGER)

-"vehicles": (id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE NOT NULL, country TEXT NOT NULL, region TEXT NOT NULL, region TEXT NOT NULL, brand TEXT NOT NULL, name TEXT NOT NULL, transmission TEXT NOT NULL, color TEXT NOT NULL, year NUMERIC NOT NULL, mileage INTEGER NOT NULL, price INTEGER NOT NULL, extra_description TEXT, image_dir TEXT NOT NULL, seller_id INTEGER NOT NULL, buyer_id INTEGER, image_file TEXT NOT NULL, date_of_transaction TEXT)

-"support": (id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE NOT NULL, email TEXT NOT NULL, message TEXT NOT NULL, date TEXT NOT NULL)

Lastly for the files, "project_functions.py" has functions which are used inside app.py. These are: login_required(f), which forces the user to log in before accessing certain routes; usd(value), for formatting to usd; check_card(number), which verifies that the user's card is valid; and algorithm_card(number, length), which uses Luhn's algorithm used to verify the card.

Then, there is the folders. The first folder is "flask_session", which is where the sessions are stored. Secondly, "static", which is a folder that contains images and the "styles.css" file. The folders inside static are:

-"/car_images_selling/\[user's id\]/\[car's id\]/": contains the images for the cars that have been published.

-"/misc/": contains the logo and some icons.

-"/temp/\[user's id\]/car_images/": temporarily saves images after uploading to the /sell route and before confirming the sale.

The last folder in final_project is "templates", which contains all the HTML files used. According to the route in which they are used, we can group them as follows:

-/: country.html, index.html, search.html

-/results: results.html, search.html

-/search: search.html

-/register: register.html

-/login: login.html

-/logout: None

-/account: account.html

-/region: region.html

-/support: support.html

-/sell: sell_brand.html, sell_name.html, sell_color.html, sell_transmission.html, sell_year_mileage.html, sell_img.html, sell_price.html, sell_confirmation.html

-/about: about.html

-/car: car.html, search.html

-/buy: buy.html

-/history: history.html

"layout.html" is used in the whole page, as it serves as a structure for the webpages.

When it comes to debates between decisions I had, as the creator of the page, there is only one and it was wether to use real or fake money. I knew that if I used real money, the page would be even closer to have a real use. However, money is a truly complex matter, and with my knowledge and capacities, the page would have been really unsecure. Thus, I decided to use a fake system of money in order to have a simple yet solid foundation for future potential.

There were not many other choices I had to do, though a lot of matters started appearing throughout the development of the page. For example, the /history route and process was not thought about from the beginning, thus, if you run "sqlite3 database.db" and type ".schema", you are going to see in the vehicles table that the buyer_id and seller_id where added via a separate command as they are not in the original "column" of data for vehicles. Another example could be the /region route. Originally, the country and the region were typed by the user, but after showing a relative the finished page, he pointed out that it should be a dropdown menu (as it is now with `<select>`s and `<option>`s). This opened the possibility to dinamically change the regions according to the country chosen, therefore I created the /region route and region.html.

This is it, thank you for visiting Enginity!

Ariel.

EDIT (Jun. 2026): I would like to point out that this project was done before I started university, thus I am aware that there are a lot of possible upgrades and optimizations to be done, though I prefer keeping the project in its original form to show it how it is.

(ESPAÑOL)

Hola!

Enginity es una aplicación web en donde el usuario puede comprar y/o vender automóviles. Esta página web, en el estado en el que se encuentra, no debe usarse en la vida real. Sin embargo, es una base sólida para una futura actualización y mejora, y tiene el potencial para ser realmente utilizada. Los lenguajes utilizados en esta aplicación son Python, SQL (SQLite3), HTML, CSS, y JavaScript y Jinja dentro de los archivos HTML.

Dentro de la carpeta "final_project", se encuentran otras 3 carpetas y 3 archivos los cuales se podrían considerar relevantes. Comenzando por los archivos, primero que nada, está "app.py", el cual es la aplicación principal y es esencial para el uso de la página. app.py contiene todas las rutas posibles que son accesibles dentro de la página, maneja lo que se carga y recibe, conecta toda la página entre sí, conecta y controla la base de datos, administra la sesión, entre otras funciones indispensables para el funcionamiento correcto de la aplicación. Las rutas que se pueden encontrar en app.py son:

-"/" (acepta GET y POST): Si el usuario no inició sesión o no seleccionó un país, la ruta renderiza una página que fuerza al usuario a seleccionar un país antes de poder ver los vehículos a la venta. Luego, muestra estos vehículos teniendo en cuenta el país y las preferencias del usuario (si las tiene).

-"/results", (acepta GET y POST): Muestra los resultados luego de usar la barra de búsqueda y acepta filtros a partir de entradas dentro de la página.

-"/search", (acepta GET): Solo se accede a esta ruta al usar la barra de búsqueda, sin realizarla, para mostrar una vista previa de los resultados. Se accede por fetch() en JavaScript.

-"/register", (acepta GET y POST): Muestra un formulario para el registro del usuario, controla las entradas, y guarda el nombre de usuario y el hash de la contraseña en la base de datos.

-"/login", (acepta GET y POST): Muestra un formulario para que el usuario inicie sesión y verifica que la información sea correcta.

-"/logout", (acepta GET): Cierra la sesión del usuario.

-"/account", (acepta GET y POST): Muestra información de la cuenta del usuario y le permite editarla.

-"/region", (acepta GET): Solo se accede a esta ruta al editar la información del usuario dentro de la ruta /account, por fetch() en JavaScript, y muestra las regiones de un país según el país seleccionado.

-"/support", (acepta GET y POST): Muestra formulario para un mensaje de soporte y guarda el mensaje en la base de datos.

-"/sell", (acepta GET y POST): Cuando se está vendiendo un vehículo, renderiza diferentes archivos HTML en un orden en específico para hacer un proceso paso a paso, y guarda el vehículo en la base de datos.

-"/about", (acepta GET): Muestra información sobre Enginity.

-"/car", (acepta GET y POST): Muestra información sobre un auto.

-"/buy", (acepta GET y POST): Muestra una confirmación de compra y guarda la transacción en la base de datos.

-"/history", (acepta GET): Muestra historial de transacciones.

Además de app.py, está la base de datos "database.db". Contiene toda la información utilizada en la aplicación. Tiene 3 tablas principales:

-"users": (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, username TEXT NOT NULL, hash TEXT NOT NULL, country TEXT, region TEXT DEFAULT 'None', phone_num INTEGER, pref_brand TEXT DEFAULT 'None', pref_transmission TEXT DEFAULT 'None', pref_year_min NUMERIC, pref_year_max NUMERIC, pref_mileage_min INTEGER, pref_mileage_max INTEGER, pref_price_min INTEGER, pref_price_max INTEGER, card INTEGER)

-"vehicles": (id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE NOT NULL, country TEXT NOT NULL, region TEXT NOT NULL, region TEXT NOT NULL, brand TEXT NOT NULL, name TEXT NOT NULL, transmission TEXT NOT NULL, color TEXT NOT NULL, year NUMERIC NOT NULL, mileage INTEGER NOT NULL, price INTEGER NOT NULL, extra_description TEXT, image_dir TEXT NOT NULL, seller_id INTEGER NOT NULL, buyer_id INTEGER, image_file TEXT NOT NULL, date_of_transaction TEXT)

-"support": (id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE NOT NULL, email TEXT NOT NULL, message TEXT NOT NULL, date TEXT NOT NULL)

Por último en cuanto a los archivos, "project_functions.py" tiene las funciones usadas dentro de app.py. Estas son: login_required(f), que fuerza al usuario a iniciar sesión antes de acceder a ciertas rutas; usd(value), para formatear a USD; check_card(number), que verifica que la tarjeta del usuario sea valida; y algorithm_card(number, length), que hace uso del algoritmo de Luhn para verificar si es un número de tarjeta posible.

Luego están las carpetas. La primera carpeta es "flask_session", donde se guardan las sesiones. Luego, "static", que contiene imágenes y al archivo "styles.css". Las carpetas dentro de static son:

-"/car_images_selling/\[user's id\]/\[car's id\]/": Contiene las imágenes de los vehículos que fueron publicados a la venta.

-"/misc/": Contiene el logo y otros íconos.

-"/temp/\[user's id\]/car_images/": Guarda temporalmente imágenes tras subirlas en la ruta /sell y previo a la confirmación de venta.

La ultima carpeta dentro de final_project es "templates", que contiene todos los archivos HTML usados. Dependiendo de la ruta donde se usen, podemos dividirlos de la siguiente manera:

-/: country.html, index.html, search.html

-/results: results.html, search.html

-/search: search.html

-/register: register.html

-/login: login.html

-/logout: None

-/account: account.html

-/region: region.html

-/support: support.html

-/sell: sell_brand.html, sell_name.html, sell_color.html, sell_transmission.html, sell_year_mileage.html, sell_img.html, sell_price.html, sell_confirmation.html

-/about: about.html

-/car: car.html, search.html

-/buy: buy.html

-/history: history.html

"layout.html" se usa en toda la página, ya que funciona de estructura para estas.

Cuando hablamos de decisiones que tuve que tomar como creador de la aplicación, solo hay una realmente significante y es si hacía uso de dinero real o falso. Sabía que si utilizaba dinero real, la página estaría mucho mas cerca de su posible uso. Sin embargo, el dinero es algo realmente complicado de tratar, y teniendo en cuenta mis conocimientos y capacidades, la página sería poco segura y sería peligroso utilizarla. Por lo tanto decidí usar un sistema falso de dinero, con tal de tener una base simple pero sólida para un futuro potencial.

No hubo muchas más decisiones que haya tenido que tomar, aunque muchos temas fueron aparecion a lo largo del desarrollo de la aplicación. Por ejemplo, la ruta /history y su proceso no es algo que tenía pensado implementar desde el principio, por lo que, si se ejecuta el comando "sqlite3 database.db" y luego ".schema", es posible ver en la tabla de vehículos que buyer_id y seller_id fueron agregados mediante un comando aparte, ya que no estan en la "columna" original de datos de vehículos. Otro ejemplo es la ruta /region. Originalmente, el país y la región eran escritos por el usuario, pero al mostrarle a un familiar la página finalizada, me recomendó que utilizara un menú desplegable (como lo está ahora con `<select>`s y `<option>`s). Estó me dió la posibilidad de cambiar dinámicamente las regiones según el país seleccionado, por lo que creé la ruta /region y el archivo region.html.

Eso es todo, gracias por visitar Enginity!

Ariel.

EDIT (jun. 2026): Me gustaría resaltar que este proyecto fue realizado previo a que inicie mi carrera universitaria, por lo que soy consciente que hay muchas mejoras y optimizaciones por hacer, pero prefiero mantener el proyecto en su forma original para poder mostrarlo como es.
