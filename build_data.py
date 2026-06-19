"""
Constrói a base consolidada de compras no outlet (Gilroy Premium Outlets, 17-18/jun/2026).
Cada linha = um item comprado. Preços em USD.
Fonte: PDF de notas fiscais (CamScanner). Identificação de produtos por descrição da nota + busca web.
"""
import pandas as pd

# Cada item: preços UNITÁRIOS. Descontos de transação (estudante 10%, first responder 10%)
# foram alocados proporcionalmente no preco_pago_unit para que os totais batam com a nota.
rows = [
    # ---------------- LACOSTE (Cash) ----------------
    ["Lacoste Gilroy Outlet","Lacoste","2026-06-18","Reg003/Tx0019","DH7863-51 / 199103870075","DH7863-51  XL/Blue - HBP","Moletom/jaqueta Lacoste (sem descrição na nota)","Moletom","Azul (HBP)","XL",1,98.00,49.00,"Dinheiro","Baixa","Código sem descrição; prefixo DH sugere moletom/fleece. Alternativa: jaqueta leve. Line discount -$49"],
    ["Lacoste Gilroy Outlet","Lacoste","2026-06-18","Reg003/Tx0019","GH353T-51 / 197789306086","GH353T-51  Men's Lightweight  XL/Bordeaux - BZD","Moletom leve Lacoste (Bordeaux)","Moletom","Bordeaux","XL",1,70.00,35.00,"Dinheiro","Média","'Men's Lightweight' = moletom/suéter leve. Line discount -$35"],
    ["Lacoste Gilroy Outlet","Lacoste","2026-06-18","Reg003/Tx0019","GH314T-51 / 19575009...","GH314T-51  Men's Sport Colorblock  XL Red/White/Orange - XIU","Moletom/jaqueta esportiva colorblock Lacoste","Moletom","Vermelho/Branco/Laranja","XL",1,75.00,22.50,"Dinheiro","Média","FINAL SALE. 'Sport Colorblock' = peça esportiva colorblock. Line discount -$52,50"],

    # ---------------- BANANA REPUBLIC (Cash) ----------------
    ["Banana Republic Outlet","Banana Republic","2026-06-18","1583","889388-051-0002","MIDWEIGHT CREW","Suéter/moletom gola redonda midweight (Banana Republic)","Moletom","-","-",1,35.00,15.75,"Dinheiro","Média-Alta","50% off + cupom EDUCATE10 (10%). Tag '214 - M KNIT 50% 5'"],

    # ---------------- THE NORTH FACE (Cash) ----------------
    ["The North Face Gilroy","The North Face","2026-06-18","205435","00197805792442","M CNYNLNDS 1/2 ZIP  Summit Navy Heather","North Face Canyonlands 1/2 Zip Fleece (Summit Navy Heather)","Moletom","Summit Navy Heather","L",1,80.00,28.80,"Dinheiro","Alta","NF0A5G9W. Inclui 10% desc. estudante alocado"],
    ["The North Face Gilroy","The North Face","2026-06-18","205435","00197642126639","M CNYNLNDS 1/2 ZIP  TNF Medium Grey","North Face Canyonlands 1/2 Zip Fleece (TNF Medium Grey)","Moletom","TNF Medium Grey","L",1,80.00,28.80,"Dinheiro","Alta","NF0A5G9W. Inclui 10% desc. estudante alocado"],
    ["The North Face Gilroy","The North Face","2026-06-18","205435","00198266054131","M ALTO BIONIC JACKET TNF Black-NPF","North Face Apex Bionic Jacket (softshell preto) — rótulo na nota: 'Alto Bionic'","Jaqueta","TNF Black-NPF","L",1,180.00,62.99,"Dinheiro","Alta","Cor Black-NPF = Apex Bionic. Inclui 10% desc. estudante alocado"],

    # ---------------- POLO RALPH LAUREN (Mastercard) ----------------
    ["Polo Ralph Lauren Factory","Polo Ralph Lauren","2026-06-18","295410","885139753450","S/S FANCY","Camisa/polo manga curta Ralph Lauren (estilo 'Fancy') - cor 1","Camisa","-","-",1,59.50,40.16,"Mastercard (crédito)","Baixa","'S/S FANCY' = provável camisa sport estampada manga curta. Alternativa: polo. Promo -$14,87 + MKTG 10%"],
    ["Polo Ralph Lauren Factory","Polo Ralph Lauren","2026-06-18","295410","885139464028","S/S FANCY","Camisa/polo manga curta Ralph Lauren (estilo 'Fancy') - cor 2","Camisa","-","-",1,59.50,40.17,"Mastercard (crédito)","Baixa","Segunda cor do mesmo estilo. Promo -$14,87 + MKTG 10%"],

    # ---------------- NIKE (Visa débito) ----------------
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00196975441105","NIKE DOWNSHIFTER 13  Sz 10","Nike Downshifter 13 (tênis de corrida)","Tênis","-","10",1,54.99,49.49,"Visa (débito)","Alta","-10% transação"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00888410207482","NIKE COURT ROYALE  Sz 10","Nike Court Royale (tênis casual)","Tênis","-","10",1,49.99,26.99,"Visa (débito)","Alta","Remarcado p/ $29,99 (-$20) e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00102499134938","M NK FLX SHORT CORE  Sz 36","Nike Flex Short Core (shorts golfe/tênis)","Short","-","36",1,44.99,28.34,"Visa (débito)","Alta","-30% golf+tennis e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00088409763753","M NK FLX SHORT CORE  Sz 36","Nike Flex Short Core (shorts golfe/tênis)","Short","-","36",1,44.99,28.34,"Visa (débito)","Alta","-30% golf+tennis e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00196604769037","M NK DF ACD23 SHORT K BR  Sz L","Nike Dri-FIT Academy 23 Short (futebol, malha, c/ brief)","Short","-","L",1,19.99,17.99,"Visa (débito)","Alta","-10% transação"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00197859344673","M NK DF STRIDE 7IN BF SHRT  Sz L","Nike Dri-FIT Stride 7\" Short (corrida, c/ brief)","Short","-","L",1,39.99,28.79,"Visa (débito)","Alta","-20% run shorts e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00196153060661","M NK DF ACD23 SHORT K BR  Sz L","Nike Dri-FIT Academy 23 Short (futebol, malha, c/ brief)","Short","-","L",1,19.99,17.99,"Visa (débito)","Alta","-10% transação"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00195870397906","M NK DF STRIDE 5IN BF SHRT  Sz L","Nike Dri-FIT Stride 5\" Short (corrida, c/ brief)","Short","-","L",1,39.99,28.79,"Visa (débito)","Alta","-20% run shorts e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00088408258229","U NK ED PLUS CUSH NS 3PR  Sz L","Nike Everyday Plus Cushioned No-Show (meias, 3 pares)","Acessório","-","L",1,22.00,14.85,"Visa (débito)","Alta","-25% equip e -10%"],
    ["Nike Factory Store Gilroy","Nike","2026-06-18","55164","00088408258229","U NK ED PLUS CUSH NS 3PR  Sz L","Nike Everyday Plus Cushioned No-Show (meias, 3 pares)","Acessório","-","L",1,22.00,14.85,"Visa (débito)","Alta","-25% equip e -10%"],

    # ---------------- CALVIN KLEIN #1 (Cash) ----------------
    ["Calvin Klein Gilroy (842-9132)","Calvin Klein","2026-06-18","s/nº (842-9132)","198294090316","LOGO EMBROIDERY RECY","Calvin Klein boné com logo bordado (recycled)","Acessório","-","-",1,39.00,16.85,"Dinheiro","Alta","'40% off HATS' confirma boné. +20% loja +10% estudante"],
    ["Calvin Klein Gilroy (842-9132)","Calvin Klein","2026-06-18","s/nº (842-9132)","197316584222","SS REFINED SOLID LIQD","Calvin Klein Liquid Touch Tee (camiseta manga curta)","Camiseta","-","-",1,49.00,17.99,"Dinheiro","Alta","'LIQUID TOUCH TEE'. Múltiplos descontos"],
    ["Calvin Klein Gilroy (842-9132)","Calvin Klein","2026-06-18","s/nº (842-9132)","197316583867","SS REFINED SOLID LIQD","Calvin Klein Liquid Touch Tee (camiseta manga curta)","Camiseta","-","-",1,49.00,17.99,"Dinheiro","Alta","'LIQUID TOUCH TEE'. Múltiplos descontos"],

    # ---------------- UNDER ARMOUR (Cash) ----------------
    ["Under Armour Gilroy","Under Armour","2026-06-18","In-Store","197777320704","UA Movement 1/4 Zip","Under Armour Movement 1/4 Zip (moletom meio-zíper)","Moletom","-","-",1,65.00,29.25,"Dinheiro","Alta","-50% + 10% First Responder"],
    ["Under Armour Gilroy","Under Armour","2026-06-18","In-Store","198634737079","UA M SARASOTA","Under Armour 'Sarasota' (provável camiseta/peça casual masc.)","Camiseta","-","-",1,25.00,11.25,"Dinheiro","Baixa","Modelo 'Sarasota' não confirmado; preço $25 sugere camiseta. -50% +10%"],
    ["Under Armour Gilroy","Under Armour","2026-06-18","In-Store","198634210671","UA Movement 1/4 Zip","Under Armour Movement 1/4 Zip (moletom meio-zíper)","Moletom","-","-",1,65.00,29.25,"Dinheiro","Alta","-50% + 10% First Responder"],
    ["Under Armour Gilroy","Under Armour","2026-06-18","In-Store","197777320698","UA Movement 1/4 Zip","Under Armour Movement 1/4 Zip (moletom meio-zíper)","Moletom","-","-",1,65.00,29.25,"Dinheiro","Alta","-50% + 10% First Responder"],
    ["Under Armour Gilroy","Under Armour","2026-06-18","In-Store","198634161553","UA Movement 1/4 Zip","Under Armour Movement 1/4 Zip (moletom meio-zíper)","Moletom","-","-",1,65.00,29.25,"Dinheiro","Alta","-50% + 10% First Responder"],

    # ---------------- NEW BALANCE (Cash) ----------------
    ["New Balance Factory Gilroy","New Balance","2026-06-18","182834","197967330926 / MS51901-BK","SPORT SHORT 5\"  MS51901-BK  L","New Balance Sport Short 5\" (preto)","Short","Preto","L",1,39.99,23.99,"Dinheiro","Alta","40% OFF ALL APP"],
    ["New Balance Factory Gilroy","New Balance","2026-06-18","182834","197968283344 / MS51901-GT","SPORT SHORT 5IN  MS51901-GT  L","New Balance Sport Short 5\" (graphite)","Short","Graphite","L",1,39.99,23.99,"Dinheiro","Alta","40% OFF ALL APP"],

    # ---------------- TIMBERLAND (Cash) ----------------
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A2ED2P47100M000","OYRV SS Garment Dye Tee  WHEAT BOOT  L","Timberland Garment Dye Tee (camiseta manga curta)","Camiseta","Wheat Boot","L",1,19.99,11.25,"Dinheiro","Alta","2 for $25 + 10% college"],
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A2ED2Z02100M000","OYRV SS Garment Dye Tee  DK SPH/DK DENIM  L","Timberland Garment Dye Tee (camiseta manga curta)","Camiseta","Dk Denim","L",1,19.99,11.25,"Dinheiro","Alta","2 for $25 + 10% college"],
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A5YR3V91100M000","OYRV US Chest Logo Tee  MGH/WHITE  L","Timberland Chest Logo Tee (camiseta manga curta)","Camiseta","MGH/White","L",1,19.99,11.25,"Dinheiro","Alta","2 for $25 + 10% college"],
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A5YR3Y94100M000","OYRV US Chest Logo Tee  SAFARI  L","Timberland Chest Logo Tee (camiseta manga curta)","Camiseta","Safari","L",1,19.99,11.25,"Dinheiro","Alta","2 for $25 + 10% college"],
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A5PYD214100L000","38mm Classic Rev Belt MDBRN  BROWN","Timberland Cinto reversível 38mm (couro, marrom)","Acessório","Brown","L",1,32.20,28.98,"Dinheiro","Alta","10% college"],
    ["Timberland Gilroy","Timberland","2026-06-18","140262","TB0A5PYD214100M000","38mm Classic Rev Belt MDBRN  BROWN","Timberland Cinto reversível 38mm (couro, marrom)","Acessório","Brown","M",1,32.20,28.98,"Dinheiro","Alta","10% college"],

    # ---------------- ADIDAS (Cash) ----------------
    ["adidas Gilroy (6114)","adidas","2026-06-18","s/nº","KD2949","WE BAS WV SHO  GREF  L 9\"","adidas Workout Essentials Base Woven Short 9\" (grey five)","Short","Grey Five","L",1,35.00,14.00,"Dinheiro","Alta","KD2949 confirmado. 60% OFF RED TAG"],
    ["adidas Gilroy (6114)","adidas","2026-06-18","s/nº","KA3549","WE BAS WV SHO  BLAC  L 7\"","adidas Workout Essentials Base Woven Short 7\" (preto)","Short","Preto","L",1,35.00,21.00,"Dinheiro","Alta","Mesma linha (Workout Essentials Base Woven). 40% OFF"],
    ["adidas Gilroy (6114)","adidas","2026-06-18","s/nº","JL4219","U ORI TREF 2.0 6-P  MGRE  L","adidas Originals Trefoil 2.0 Crew Socks (6 pares, cinza)","Acessório","Medium Grey","L",1,26.00,16.00,"Dinheiro","Alta","Meias Trefoil 6-pack. 'NOW PRICING' $16"],

    # ---------------- BOSS (Cash) ----------------
    ["BOSS Outlet Gilroy","BOSS (Hugo Boss)","2026-06-18","80576","015344493098","DERBY - Black - 10","BOSS Sapato Derby de couro (preto)","Sapato","Preto","10",1,155.00,93.00,"Dinheiro","Alta","Group Discount 40%"],
    ["BOSS Outlet Gilroy","BOSS (Hugo Boss)","2026-06-18","80576","627920553111","POLO - Open White - M","BOSS Camisa polo (Open White)","Polo","Open White","M",1,115.00,69.00,"Dinheiro","Alta","Group Discount 40%"],
    ["BOSS Outlet Gilroy","BOSS (Hugo Boss)","2026-06-18","80576","015344250301","LOUNGEWEAR_T_SHIRT - Light/Pastel Grey - M","BOSS Camiseta loungewear (cinza claro)","Camiseta","Light/Pastel Grey","M",1,59.00,35.40,"Dinheiro","Alta","Group Discount 40%"],
    ["BOSS Outlet Gilroy","BOSS (Hugo Boss)","2026-06-18","80576","627919253220","POLO - Dark Beige - M","BOSS Camisa polo (Dark Beige)","Polo","Dark Beige","M",1,106.00,63.60,"Dinheiro","Alta","Group Discount 40%"],

    # ---------------- LULULEMON (Cash) ----------------
    ["lululemon Gilroy","lululemon","2026-06-18","91827","147175622","Textured Knit Crewneck Sweater  L","lululemon Textured Knit Crewneck Sweater (suéter)","Moletom","-","L",1,59.00,59.00,"Dinheiro","Alta","Preço outlet 'We Made Too Much'; MSRP original não impresso na nota (economia real provavelmente maior)"],
    ["lululemon Gilroy","lululemon","2026-06-18","91827","148232031","Steady State Half Zip  TRNV  L","lululemon Steady State Half Zip (meio-zíper, True Navy)","Moletom","True Navy","L",1,59.00,59.00,"Dinheiro","Alta","Preço outlet; MSRP original não impresso na nota"],

    # ---------------- SAMSONITE (Visa pré-pago) ----------------
    ["Samsonite Gilroy II","Samsonite","2026-06-18","013878","78257XXXX / UPC 043202721434","FREEFORM SPINNER 28","Samsonite Freeform Spinner 28\" (mala rígida c/ rodas)","Outro","-","28\"",1,299.99,189.99,"Visa (pré-pago)","Alta","Mala de viagem hardside. 'You Saved $110'"],

    # ---------------- CALVIN KLEIN #2 (Cash) ----------------
    ["Calvin Klein Gilroy (847-3128)","Calvin Klein","2026-06-18","s/nº (847-3128)","196669258149","SS TECH PIQUE ZIP POL","Calvin Klein Move Tech Piqué Zip Polo (polo com zíper)","Polo","-","-",1,89.00,38.45,"Dinheiro","Alta","'MOVE TECH POLO'. -40% +20% loja +10% estudante"],
    ["Calvin Klein Gilroy (847-3128)","Calvin Klein","2026-06-18","s/nº (847-3128)","790812270561","HIP BRIEF 3 PK","Calvin Klein Hip Brief (cueca, pacote c/ 3)","Acessório","-","-",1,52.50,26.46,"Dinheiro","Alta","-30% multipacks +20% loja +10% estudante"],

    # ---------------- UNIQLO (Visa) - 17/jun, San Jose ----------------
    ["UNIQLO Westfield Valley Fair","UNIQLO","2026-06-17","0152-2026-06-17-31-0108","2000214022957","COTTON BOXER BRIEFS (x8)","UNIQLO Cotton Boxer Briefs (cueca boxer)","Acessório","-","-",8,7.90,7.45,"Visa","Alta","Promo multi-unidade: 8 por $59,60 (~$7,45/un). Sacola $0,10 à parte"],
]

cols = ["loja","marca","data","nota_fiscal","codigo_sku_ean","nome_na_nota","produto_identificado",
        "categoria","cor","tamanho","quantidade","preco_original_unit","preco_pago_unit",
        "forma_pagamento","confianca_identificacao","observacoes"]

df = pd.DataFrame(rows, columns=cols)
df.insert(0, "id", range(1, len(df) + 1))

# Colunas derivadas
df["total_original"] = (df["preco_original_unit"] * df["quantidade"]).round(2)
df["total_pago"]     = (df["preco_pago_unit"] * df["quantidade"]).round(2)
df["desconto_valor"] = (df["total_original"] - df["total_pago"]).round(2)
df["desconto_pct"]   = (df["desconto_valor"] / df["total_original"]).round(4)

ordem = ["id","loja","marca","data","nota_fiscal","codigo_sku_ean","nome_na_nota",
         "produto_identificado","categoria","cor","tamanho","quantidade",
         "preco_original_unit","preco_pago_unit","total_original","total_pago",
         "desconto_valor","desconto_pct","forma_pagamento","confianca_identificacao","observacoes"]
df = df[ordem]

df.to_csv("compras_outlet.csv", index=False, encoding="utf-8-sig")

# Sanidade: conferir totais por loja vs notas
print("Linhas:", len(df), "| Itens (qtd):", int(df.quantidade.sum()))
print("Total original: $%.2f" % df.total_original.sum())
print("Total pago:     $%.2f" % df.total_pago.sum())
print("Total economia: $%.2f" % df.desconto_valor.sum())
print("Desconto médio ponderado: %.1f%%" % (100*df.desconto_valor.sum()/df.total_original.sum()))
print("\nPor loja (total pago):")
print(df.groupby("loja").total_pago.sum().round(2).sort_values(ascending=False).to_string())
