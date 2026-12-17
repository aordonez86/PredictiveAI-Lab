import random,re
from dataclasses import dataclass

FAMILIES={
"bank":(["Urgente: su cuenta será bloqueada. Confirme en [ENLACE]","Comparta el código [CÓDIGO] para cancelar un cobro"],["[ENTIDAD] informa que su extracto ya está disponible en la aplicación oficial","Revise sus movimientos ingresando directamente a la aplicación"]),
"commerce":(["Oferta termina hoy. Transfiera a esta cuenta personal para separar","Pago rechazado. Actualice la tarjeta en [ENLACE]"],["Su pedido fue confirmado. Consulte el estado desde la tienda oficial","La factura de su compra está disponible en su cuenta"]),
"delivery":(["Paquete retenido. Pague una tasa en [ENLACE]","Confirme datos y clave para recibir su envío"],["Su paquete está en reparto. No se requiere ningún pago adicional","Recoja el envío con su documento en el punto autorizado"]),
"prize":(["Ganó un premio. Envíe dinero para liberarlo","Lotería internacional solicita sus datos bancarios para pagar"],["El concurso publicó sus ganadores en el sitio oficial","Gracias por participar. No fue seleccionado en esta ocasión"]),
"family":(["Soy un familiar con nuevo número. Necesito transferencia urgente","No puedo hablar. Pague esta deuda ahora y luego explico"],["Llegué bien. Llámame al número que ya tienes guardado","La reunión familiar sigue a la misma hora acordada"]),
"government":(["[ENTIDAD] exige pago inmediato por enlace para evitar sanción","Actualice su identidad y contraseña en [ENLACE]"],["[ENTIDAD] publicó una comunicación en su portal institucional","La cita puede consultarse con el número de radicado oficial"]),
"account":(["Detectamos acceso extraño. Envíe su clave para proteger la cuenta","Sesión expira en minutos. Valide en [ENLACE]"],["Se inició sesión. Si no fue usted, use la aplicación oficial","Su contraseña fue cambiada desde el portal oficial"]),
"charity":(["Emergencia: transfiera hoy a una cuenta personal","Done ahora mediante este enlace desconocido"],["La fundación publica sus canales de donación verificados","El informe anual de la organización está disponible públicamente"]),
"appointment":(["Su cita será cancelada si no paga por [ENLACE]","Envíe foto de su tarjeta para confirmar la consulta"],["Recuerde su cita. Confirme desde el canal habitual","La institución reprogramó la cita sin solicitar pagos"]),
"utility":(["Corte inmediato de energía. Pague a esta cuenta personal","Factura vencida. Entregue su clave en [ENLACE]"],["La factura está disponible en la oficina virtual oficial","El mantenimiento programado aparece en el portal de la empresa"])}

@dataclass(frozen=True)
class Message: text:str; label:int; family:str

def messages(seed=86,per_family=100):
    rng=random.Random(seed);rows=[];prefixes=("Aviso","Información","Mensaje","Notificación","Atención");ambiguous=("Hay una novedad pendiente. Revise cuando sea posible","Necesitamos confirmar información sobre una solicitud","Se registró un cambio relacionado con su cuenta")
    for family,(risks,safe) in FAMILIES.items():
        for index in range(per_family):
            label=index%2;text=rng.choice(ambiguous) if rng.random()<.18 else rng.choice(risks if label else safe);text=f"{rng.choice(prefixes)}: {text}"
            if rng.random()<.3:
                text += " Verifique por canales oficiales." if label else " Recuerde: nunca comparta claves ni pague desde enlaces inesperados."
            rows.append(Message(text,label,family))
    rng.shuffle(rows);return rows

def split(rows):
    test_families={"delivery","family","government"};train=[row for row in rows if row.family not in test_families];test=[row for row in rows if row.family in test_families]
    assert {r.family for r in train}.isdisjoint({r.family for r in test});return train,test

def redact(text):
    text=re.sub(r'https?://\S+|www\.\S+','[ENLACE]',text,flags=re.I);text=re.sub(r'[\w.+-]+@[\w.-]+','[CORREO]',text);text=re.sub(r'\b\d{4,}\b','[NÚMERO]',text);return text

def rules(text):
    value=redact(text).lower();signals=[]
    checks=(("urgency",r'urgente|inmediato|minutos|hoy'),("secret",r'clave|contraseña|código|tarjeta'),("payment",r'transfiera|pague|dinero|cuenta personal'),("link",r'\[enlace\]'))
    for name,pattern in checks:
        if re.search(pattern,value):signals.append(name)
    return signals
