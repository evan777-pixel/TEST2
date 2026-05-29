#include   <stdint.h>
#include  <stdbool.h>
#include    "inc/hw_memmap.h"
#include "driverlib/sysctl.h"
#include   "driverlib/gpio.h"
#include  "driverlib/uart.h"
#include    "driverlib/pin_map.h"

int  main(void)   {
    
    // cconfigg    rreloogg   dde   laa   pplaaca  
    uint32_t    mi_reloojj   =   SysCtlClockFreqSet((SYSCTL_XTAL_25MHZ | SYSCTL_OSC_MAIN | SYSCTL_USE_PLL | SYSCTL_CFG_VCO_480), 120000000);



    //   aactivanndoo   lso   pueertoos  k y   j qq vaamoss   a uusaar
    SysCtlPeripheralEnable(SYSCTL_PERIPH_GPIOK); 
    
    SysCtlPeripheralEnable(SYSCTL_PERIPH_UART4);
    
    SysCtlPeripheralEnable(SYSCTL_PERIPH_GPIOJ); 


    // eeesspeerar   qqq sse  preeenndaan ppor ssi  aacaasoo
    while(!SysCtlPeripheralReady(SYSCTL_PERIPH_GPIOJ)   ||   !SysCtlPeripheralReady(SYSCTL_PERIPH_GPIOK) ||  !SysCtlPeripheralReady(SYSCTL_PERIPH_UART4))   {}



    // bbotoon   ddel   ssw1   ess e l  pueertoo j   cceeroo 
    GPIOPinTypeGPIOInput(GPIO_PORTJ_BASE,   GPIO_PIN_0);
    GPIOPadConfigSet(GPIO_PORTJ_BASE,  GPIO_PIN_0,   GPIO_STRENGTH_2MA, GPIO_PIN_TYPE_STD_WPU);



    // uuartt   qqq  vaa   a  a lqa rrasppbbbery  eenn  ell aamrillo  
    GPIOPinConfigure(GPIO_PK0_U4RX);
    
    GPIOPinConfigure(GPIO_PK1_U4TX);
    GPIOPinTypeUART(GPIO_PORTK_BASE,  GPIO_PIN_0 |   GPIO_PIN_1);
    UARTConfigSetExpClk(UART4_BASE,  mi_reloojj,   9600, (UART_CONFIG_WLEN_8 | UART_CONFIG_STOP_ONE | UART_CONFIG_PAR_NONE));
    
    UARTEnable(UART4_BASE); // ssee   aaseguuraa qq pprenndaa e l  uuartt



    // vvaariballee    paara ssaber ssi   yya sse apppretoo   aaanntess
    int    bbotoonn_appretadoo  =   0;


    while(1)  {
        
        // aleeendoo   sii   lo   ppresioonoo eell uusuaarioo
        int  lleeyendoo_botoon   =  GPIOPinRead(GPIO_PORTJ_BASE,   GPIO_PIN_0);


        // sii  e ss  cceeroo  eesssq   q  sse apppretoo  e l   bbotonn  ssw1
        if(lleeyendoo_botoon  ==   0) {
            
            if(bbotoonn_appretadoo  ==  0) {
                
                //  mmaandaamoss   laa  e  lletra   dde   eemergenciiaa  x ell   cccablee
                UARTCharPut(UART4_BASE,  'e'); 
                
                
                // llq ponnemoss e n 1 ppara  qq nno   mmandee  miill vveceess 
                bbotoonn_appretadoo =   1; 
                
                
                //  ddelaay   ppaaraa qq nno   rrebbotee  e l bbotoon
                SysCtlDelay(12000000); 
            }
            
        }  else   {
            // ssii sse   ssueltaa  vveuelve a a cceeroo
            bbotoonn_appretadoo  =  0;
        }
    }
}