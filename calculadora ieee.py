from decimal import Decimal, ROUND_FLOOR, getcontext

getcontext().prec = 100
BIAS = 127
FRAC_BITS = 23


def ler_decimal(texto: str) -> Decimal:
    return Decimal(texto.strip().replace(",", "."))


def arredondar_par(valor: Decimal) -> int:
    inteiro = int(valor.to_integral_value(rounding=ROUND_FLOOR))
    resto = valor - inteiro
    if resto > Decimal("0.5") or (resto == Decimal("0.5") and inteiro % 2):
        inteiro += 1
    return inteiro


def codificar(valor: Decimal) -> str:
    sinal = 1 if valor.is_signed() else 0
    numero = abs(valor)

    if numero == 0:
        return f"{sinal}00000000" + "0" * 23

    expoente = 0
    normalizado = numero
    while normalizado >= 2:
        normalizado /= 2
        expoente += 1
    while normalizado < 1 and expoente > -126:
        normalizado *= 2
        expoente -= 1

    if expoente > 127:                         
        return f"{sinal}" + "1" * 8 + "0" * 23

    if numero < Decimal(2) ** -126:            
        fracao = arredondar_par(numero * (Decimal(2) ** 149))
        if fracao == 0:                        
            return f"{sinal}00000000" + "0" * 23
        if fracao >= 2**23:                    
            return f"{sinal}00000001" + "0" * 23
        return f"{sinal}00000000{fracao:023b}"

    fracao = arredondar_par((normalizado - 1) * (2**23))
    if fracao == 2**23:                        
        fracao = 0
        expoente += 1
    if expoente > 127:
        return f"{sinal}" + "1" * 8 + "0" * 23

    campo_expoente = expoente + BIAS
    return f"{sinal}{campo_expoente:08b}{fracao:023b}"


def decodificar(bits: str) -> Decimal:
    sinal = -1 if bits[0] == "1" else 1
    expoente = int(bits[1:9], 2)
    fracao = int(bits[9:], 2)

    if expoente == 255:
        return Decimal("-Infinity" if sinal < 0 else "Infinity")
    if expoente == 0:
        valor = Decimal(fracao) * (Decimal(2) ** -149)
    else:
        valor = (Decimal(1) + Decimal(fracao) / (2**23)) * (
            Decimal(2) ** (expoente - BIAS)
        )
    return Decimal(sinal) * valor


def campos(bits: str) -> str:
    return f"{bits[0]} {bits[1:9]} {bits[9:]}"


def hexadecimal(bits: str) -> str:
    return f"0x{int(bits, 2):08X}"


def calcular(a_texto: str, b_texto: str, operacao: str) -> None:
    a_original = ler_decimal(a_texto)
    b_original = ler_decimal(b_texto)

    bits_a = codificar(a_original)
    bits_b = codificar(b_original)
    a32 = decodificar(bits_a)
    b32 = decodificar(bits_b)

    resultado_exato = a32 + b32 if operacao == "+" else a32 - b32
    bits_resultado = codificar(resultado_exato)
    resultado32 = decodificar(bits_resultado)

    resultado_python = (
        float(a_texto.replace(",", ".")) + float(b_texto.replace(",", "."))
        if operacao == "+"
        else float(a_texto.replace(",", ".")) - float(b_texto.replace(",", "."))
    )

    erro_absoluto = abs(resultado32 - Decimal(str(resultado_python)))
    erro_relativo = erro_absoluto / abs(Decimal(str(resultado_python))) \
        if resultado_python != 0 else Decimal(0)

    print("\nOPERANDO A")
    print("bits:", campos(bits_a), hexadecimal(bits_a))
    print("valor armazenado:", a32)
    print("\nOPERANDO B")
    print("bits:", campos(bits_b), hexadecimal(bits_b))
    print("valor armazenado:", b32)
    print("\nRESULTADO IEEE 754 (32 bits)")
    print("bits:", campos(bits_resultado), hexadecimal(bits_resultado))
    print("decimal:", resultado32)
    print("\nCOMPARAÇÃO")
    print("Python (64 bits):", resultado_python)
    print("erro absoluto:", erro_absoluto)
    print("erro relativo:", erro_relativo)


def main() -> None:
    print("CALCULADORA IEEE 754 - PRECISÃO SIMPLES")
    a = input("Digite o primeiro número: ")
    b = input("Digite o segundo número: ")
    op = input("Operação (+ ou -): ").strip()
    if op not in {"+", "-"}:
        print("Operação inválida.")
        return
    calcular(a, b, op)

if __name__ == "__main__":
    main()
