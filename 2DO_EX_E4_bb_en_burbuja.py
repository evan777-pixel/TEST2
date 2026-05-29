import cv2
import time
import numpy as np
import tensorflow as tf
import socket
import matplotlib.pyplot as plt


# cargando el modeloo de ai para las botellas q isimos antes
modelo_botellas = tf.keras.models.load_model("/home/ivan-choque/Escritorio/mejor_modelo_botellas.keras")
nombres_botellas = ['coca', 'fanta', 'fondo', 'pepsi', 'salvietti']


# coneccion a la raspbery para escuchar el boton de emergencia
ip_rasp = "10.42.0.154"
cable_red = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
cable_red.connect((ip_rasp, 5000))

cable_red.setblocking(False)  # truco para que no se tranque la camara esperando


# variables para el conteoo 
cont_coca = 0
cont_fanta = 0
cont_pepsi = 0
cont_salvietti = 0

botella_antes = 'fondo'


camaraaa = cv2.VideoCapture(0)

print("iniciando el conteo de 1 minuto...")
print("esperando q aprietes el boton en la tiva para parar!!!")


tiempo_inicio = time.time()
tiempo_acumulado = 0
pausadooo = False


while True:
    
    # revisar si llego la letra e de la tiva por la red
    try:
        dato_tiva = cable_red.recv(1024).decode()
        
        if 'e' in dato_tiva:
            pausadooo = not pausadooo
            
            if pausadooo == True:
                print("emergenciaa activada!!! se congela todooo")
            else:
                print("saliendo de emergencia... sige contandooo")
    except:
        pass  # si no llega nada pasa de largo


    teclita = cv2.waitKey(1) & 0xFF
    if teclita == ord('q'):
        break

    ret, frame = camaraaa.read()
    if not ret:
        break


    # si esta pausado se congela el reloj
    if pausadooo == True:
        cv2.putText(frame, "PARO DE EMERGENCIA !!!", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
        cv2.putText(frame, "apreta el boton para regresar", (80, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        
        # truquito para congelar el tiempo
        tiempo_inicio = time.time() - tiempo_acumulado
        
        cv2.imshow('camara de botellas para el inge', frame)
        continue  

    
    # si no esta pausado sigue normal
    tiempo_ahora = time.time()
    tiempo_acumulado = tiempo_ahora - tiempo_inicio
    
    if tiempo_acumulado > 60: 
        break


    # haciendo chikita la imagen para predecir
    img_chika = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), (128, 128))
    img_lista = np.expand_dims(img_chika.astype('float32') / 255.0, 0)
    
    
    predd = modelo_botellas.predict(img_lista, verbose=0)
    num_mayor = np.argmax(predd[0])
    nombreee = nombres_botellas[num_mayor]


    # solo sumar si la botella cambio para no contar doble
    if nombreee != 'fondo' and nombreee != botella_antes:
        if nombreee == 'coca': cont_coca = cont_coca + 1
        if nombreee == 'fanta': cont_fanta = cont_fanta + 1
        if nombreee == 'pepsi': cont_pepsi = cont_pepsi + 1
        if nombreee == 'salvietti': cont_salvietti = cont_salvietti + 1
            
    botella_antes = nombreee 


    cv2.putText(frame, "tiempo: " + str(int(tiempo_acumulado)) + " seg", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(frame, "viendo: " + nombreee, (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    cv2.imshow('camara de botellas para el inge', frame)


camaraaa.release()
cv2.destroyAllWindows()
cable_red.close()

print("ya paso el minuto!! guardando el archiboo y el grafico...")


todo_junto = {
    'coca cola': cont_coca,
    'fanta': cont_fanta,
    'pepsi': cont_pepsi,
    'salvietti': cont_salvietti
}

# ordenando de mayor a menor con una funcion simple
ordenado = sorted(todo_junto.items(), key=lambda x: x[1], reverse=True)
top_3 = ordenado[:3]


# guardando en el escritorio
ruta_guardar = "/home/ivan-choque/Escritorio/resultados_botellas.txt"
archiboo = open(ruta_guardar, "w")
archiboo.write("resultados del conteoo de 1 minutooo\n")
archiboo.write("-------------------------------------\n")
archiboo.write("1. " + top_3[0][0] + " = " + str(top_3[0][1]) + " botellas\n")
archiboo.write("2. " + top_3[1][0] + " = " + str(top_3[1][1]) + " botellas\n")
archiboo.write("3. " + top_3[2][0] + " = " + str(top_3[2][1]) + " botellas\n")
archiboo.close()

print("se guardo bien en el archibo txt en el escritorio !!")

# aciendo la grafiica
nombres_grafica = [top_3[0][0], top_3[1][0], top_3[2][0]]
valores_grafica = [top_3[0][1], top_3[1][1], top_3[2][1]]

plt.bar(nombres_grafica, valores_grafica, color=['red', 'orange', 'blue'])
plt.title("las 3 botellas mas detectadas")
plt.xlabel("marcas")
plt.ylabel("cantidad q paso")
plt.show()