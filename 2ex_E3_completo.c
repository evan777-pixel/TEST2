#include <stdint.h>
#include <stdbool.h>
#include "inc/hw_memmap.h"
#include "inc/hw_ints.h"
#include "driverlib/sysctl.h"
#include "driverlib/gpio.h"
#include "driverlib/pin_map.h"
#include "driverlib/uart.h"
#include "driverlib/timer.h"
#include "driverlib/interrupt.h"
#include "driverlib/pwm.h"


volatile uint32_t active_led_port = 0;
volatile uint32_t active_led_pin = 0;
volatile uint8_t target_ticks = 0; 
volatile uint8_t current_ticks = 0;
volatile bool timer_running = false;


volatile uint32_t no_soda_seconds = 0; 
volatile bool motor_on = false;
uint32_t pwm_period = 0;

void Timer0AIntHandler(void) {
    TimerIntClear(TIMER0_BASE, TIMER_TIMA_TIMEOUT);

    if (timer_running) {
        current_ticks++;
        no_soda_seconds++; 
        
        //MOTOR (PWM 50% + IN3/IN4) 
        if (no_soda_seconds >= 3 && !motor_on) {
            // 1. Activar dirección (IN3/PL4 = HIGH, IN4/PL5 = LOW)
            GPIOPinWrite(GPIO_PORTL_BASE, GPIO_PIN_4 | GPIO_PIN_5, GPIO_PIN_4);
            
            // 2. Enviar pulso PWM al 50% (Enable)
            PWMPulseWidthSet(PWM0_BASE, PWM_OUT_3, pwm_period / 2); 
            motor_on = true;
        }

        // LOS LEDS 
        if (current_ticks >= target_ticks) {
            current_ticks = 0; 
            uint32_t estado_actual = GPIOPinRead(active_led_port, active_led_pin);
            if (estado_actual == 0) {
                GPIOPinWrite(active_led_port, active_led_pin, active_led_pin); 
            } else {
                GPIOPinWrite(active_led_port, active_led_pin, 0x0); 
            }
        }
    }
}

int main(void) {
    uint32_t ui32SysClock = SysCtlClockFreqSet((SYSCTL_XTAL_25MHZ | SYSCTL_OSC_MAIN | SYSCTL_USE_PLL | SYSCTL_CFG_VCO_480), 120000000);

    // 2. Habilitar periféricos (Se añade el Puerto L para IN3 e IN4)
    SysCtlPeripheralEnable(SYSCTL_PERIPH_GPIOF); 
    SysCtlPeripheralEnable(SYSCTL_PERIPH_GPIOL); // <--- PUERTO L (NUEVO)
    SysCtlPeripheralEnable(SYSCTL_PERIPH_GPIOK);
    SysCtlPeripheralEnable(SYSCTL_PERIPH_TIMER0);
    SysCtlPeripheralEnable(SYSCTL_PERIPH_UART4);
    SysCtlPeripheralEnable(SYSCTL_PERIPH_PWM0); 

    while(!SysCtlPeripheralReady(SYSCTL_PERIPH_GPIOF) || 
          !SysCtlPeripheralReady(SYSCTL_PERIPH_GPIOL) || // <--- PUERTO L
          !SysCtlPeripheralReady(SYSCTL_PERIPH_PWM0) || 
          !SysCtlPeripheralReady(SYSCTL_PERIPH_TIMER0)) {}

    // 3. Configurar pines PF1 y PF2 (LEDs)
    GPIOPinTypeGPIOOutput(GPIO_PORTF_BASE, GPIO_PIN_1 | GPIO_PIN_2);
    GPIOPinWrite(GPIO_PORTF_BASE, GPIO_PIN_1 | GPIO_PIN_2, 0x0);

    // 3.1 Configurar pines PL4 y PL5 (IN3 e IN4 del Motor)
    GPIOPinTypeGPIOOutput(GPIO_PORTL_BASE, GPIO_PIN_4 | GPIO_PIN_5);
    GPIOPinWrite(GPIO_PORTL_BASE, GPIO_PIN_4 | GPIO_PIN_5, 0x0); // Motor frenado al inicio

    // 4. Configurar pin PF3 para PWM (Enable del Motor)
    GPIOPinConfigure(GPIO_PF3_M0PWM3);
    GPIOPinTypePWM(GPIO_PORTF_BASE, GPIO_PIN_3);

    // 5. Configurar Módulo PWM0 (1 kHz)
    pwm_period = ui32SysClock / 1000; 
    PWMGenConfigure(PWM0_BASE, PWM_GEN_1, PWM_GEN_MODE_DOWN | PWM_GEN_MODE_NO_SYNC);
    PWMGenPeriodSet(PWM0_BASE, PWM_GEN_1, pwm_period);
    PWMPulseWidthSet(PWM0_BASE, PWM_OUT_3, 0); 
    PWMOutputState(PWM0_BASE, PWM_OUT_3_BIT, true);
    PWMGenEnable(PWM0_BASE, PWM_GEN_1);

    // 6.  UART4
    GPIOPinConfigure(GPIO_PK0_U4RX);
    GPIOPinConfigure(GPIO_PK1_U4TX);
    GPIOPinTypeUART(GPIO_PORTK_BASE, GPIO_PIN_0 | GPIO_PIN_1);
    UARTConfigSetExpClk(UART4_BASE, ui32SysClock, 9600, (UART_CONFIG_WLEN_8 | UART_CONFIG_STOP_ONE | UART_CONFIG_PAR_NONE));

    // 7. Timer0A
    TimerConfigure(TIMER0_BASE, TIMER_CFG_PERIODIC);
    TimerLoadSet(TIMER0_BASE, TIMER_A, ui32SysClock - 1); 
    TimerIntRegister(TIMER0_BASE, TIMER_A, Timer0AIntHandler);
    IntEnable(INT_TIMER0A);
    TimerIntEnable(TIMER0_BASE, TIMER_TIMA_TIMEOUT);
    IntMasterEnable(); 

    TimerEnable(TIMER0_BASE, TIMER_A);

    while(1) {
        if(UARTCharsAvail(UART4_BASE)) {
            int32_t letra_recibida = UARTCharGetNonBlocking(UART4_BASE);

            if(letra_recibida == 'c' || letra_recibida == 's') { 
                no_soda_seconds = 0; 
                
                // Si el motor estaba encendido, apagarlo cortando el PWM y los IN
                if(motor_on) {
                    PWMPulseWidthSet(PWM0_BASE, PWM_OUT_3, 0); 
                    GPIOPinWrite(GPIO_PORTL_BASE, GPIO_PIN_4 | GPIO_PIN_5, 0x0); // Freno activo en PL4 y PL5
                    motor_on = false;
                }
                
                // Manejo de LEDs
                GPIOPinWrite(GPIO_PORTF_BASE, GPIO_PIN_1 | GPIO_PIN_2, 0x0); 
                active_led_port = GPIO_PORTF_BASE;
                active_led_pin = (letra_recibida == 'c') ? GPIO_PIN_1 : GPIO_PIN_2; // PF1 para 'c', PF2 para 's'
                target_ticks = 1; 
                current_ticks = 0;
                timer_running = true;
            } 
            else if(letra_recibida == '0' || letra_recibida == 'f' || letra_recibida == 'p') { 
                if (timer_running) {
                    target_ticks = 3; 
                }
            }
        }
    }
}
