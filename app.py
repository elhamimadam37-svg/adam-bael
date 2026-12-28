import streamlit as st
import math

st.set_page_config(page_title="Adam Elhamim - Poteaux", layout="wide")

st.title("🏗️ Adam Elhamim - Dimensionnement des Poteaux (BAEL)")
st.write("الحساب الدقيق لتسليح الأعمدة بناءً على المخطط الرسمي (Organigramme Poteaux en Compression Centrée)")

# ----------------------------------------------------
# 1. Données (المدخلات)
# ----------------------------------------------------
st.header("1. Données (المعطيات والمدخلات)")
col_in1, col_in2, col_in3 = st.columns(3)

with col_in1:
    st.subheader("📐 Section (المقطع)")
    shape = st.selectbox("Type de section:", ["Rectangulaire", "Circulaire"])
    if shape == "Rectangulaire":
        a = st.number_input("عرض العمود a (m):", value=0.25, step=0.05, format="%.2f")
        b = st.number_input("ارتفاع العمود b (m):", value=0.30, step=0.05, format="%.2f")
    else:
        d = st.number_input("قطر العمود D (m):", value=0.30, step=0.05, format="%.2f")
        a = d
        b = d

with col_in2:
    st.subheader("⚖️ Charges & Longueur (الأحمال والطول)")
    G = st.number_input("الحمولة الدائمة G (kN):", value=300.0, step=10.0)
    Q = st.number_input("الحمولة المتغيرة Q (kN):", value=100.0, step=10.0)
    
    poteau_rive = st.selectbox("نوع العمود (Majoration Nu):", [
        "عمود عادي (Pas de majoration)",
        "عمود حافة رئيسي (+15% : Plus de 2 poteaux de rive)",
        "عمود حافة فرعي (+10% : 1 poteau de rive)"
    ])
    
    l0 = st.number_input("الطول الحر للعمود L0 (m):", value=3.00, step=0.10)
    liaison = st.selectbox("Longueur de flambement Lf:", [
        "Bâtiment courant (Lf = 0.7 x L0)",
        "Articulé - Articulé (Lf = 1.0 x L0)",
        "Encastré - Libre (Lf = 2.0 x L0)",
        "Encastré - Articulé (Lf = 0.707 x L0)"
    ])

with col_in3:
    st.subheader("🧪 Matériaux & Application (الخصائص وزمن الأحمال)")
    fc28 = st.number_input("fc28 (MPa):", value=25.0, step=1.0)
    fe = st.number_input("fe (MPa):", value=500.0, step=10.0)
    
    st.write("**تطبيق الأحمال (Application des charges):**")
    k_charge = st.radio(
        "",
        [
            "Moitié des charges appliquée après 90j (α = α)",
            "Moitié des charges appliquée avant 90j (α = α / 1.10)",
            "Majeure partie des charges appliquée à j < 28j (α = α / 1.20)"
        ]
    )

st.divider()

# ----------------------------------------------------
# الحسابات الأولية
# ----------------------------------------------------
if "0.7 x L0" in liaison:
    lf = 0.7 * l0
elif "1.0 x L0" in liaison:
    lf = 1.0 * l0
elif "2.0 x L0" in liaison:
    lf = 2.0 * l0
else:
    lf = 0.707 * l0

Nu_base = 1.35 * G + 1.50 * Q
if "+15%" in poteau_rive:
    Nu_kN = Nu_base * 1.15
elif "+10%" in poteau_rive:
    Nu_kN = Nu_base * 1.10
else:
    Nu_kN = Nu_base

Nu_MN = Nu_kN / 1000.0

st.subheader("📌 الأحمال وطول الانبعاج المحسوب:")
st.write(f"• **Combinaison de base Nu** = 1.35G + 1.50Q = **{Nu_base:.2f} kN**")
st.write(f"• **Nu final (مع الزيادة إن وجدت)** = **{Nu_kN:.2f} kN** = **{Nu_MN:.4f} MN**")
st.write(f"• **Longueur de flambement Lf** = **{lf:.2f} m**")

st.divider()

# ----------------------------------------------------
# 2. Élancement λ & Flambage α
# ----------------------------------------------------
st.header("2. Élancement (λ) & Coefficient de flambage (α)")

if shape == "Rectangulaire":
    lambd = 2 * math.sqrt(3) * (lf / a)
    B = a * b
    perimetre = 2 * (a + b)
else:
    lambd = 4 * (lf / d)
    B = math.pi * (d ** 2) / 4.0
    perimetre = math.pi * d

st.write(f"• **Élancement λ = {lambd:.2f}**")

if lambd > 70:
    st.error("❌ **λ > 70**: Pas de compression centrée pur -> **Flexion composée** (يجب زيادة مقطع العمود).")
else:
    st.success("✅ **λ ≤ 70**: Pas de flambement excessif.")
    
    if lambd <= 50:
        alpha = 0.85 / (1 + 0.2 * ((lambd / 35) ** 2))
    else:
        alpha = 0.60 * ((50 / lambd) ** 2)
    
    if "1.10" in k_charge:
        alpha = alpha / 1.10
    elif "1.20" in k_charge:
        alpha = alpha / 1.20

    st.write(f"• **Coefficient de flambage α = {alpha:.4f}**")

    st.divider()

    # ----------------------------------------------------
    # 3. Section réduite (Br) & Ath
    # ----------------------------------------------------
    st.header("3. Section réduite (Br) & Armatures théoriques (Ath)")

    if shape == "Rectangulaire":
        Br = (a - 0.02) * (b - 0.02)
    else:
        Br = math.pi * ((d - 0.02) ** 2) / 4.0

    st.write(f"• **Br = {Br:.4f} m²**")

    gamma_b = 1.5
    gamma_s = 1.15
    fbu = fc28 / (0.9 * gamma_b)

    term1 = Nu_MN / alpha
    term2 = Br * fbu
    Ath_m2 = (term1 - term2) * (gamma_s / fe)
    Ath_cm2 = Ath_m2 * 10000.0

    if Ath_cm2 < 0:
        Ath_cm2 = 0.0
        st.info("💡 **Ath ≤ 0**: الخرسانة بمفردها كافية لتحمل الجهد المحوري بدون تسليح نظري.")
    else:
        st.write(f"• **Ath calculée = {Ath_cm2:.2f} cm²**")

    st.divider()

    # ----------------------------------------------------
    # 4. Armatures minimales (Amin) & Asc finale
    # ----------------------------------------------------
    st.header("4. Armatures minimales (Amin) & Section retenue (Asc)")

    A_4u = 4.0 * perimetre
    A_02B = (0.2 * (B * 10000.0)) / 100.0

    Amin_cm2 = max(A_4u, A_02B)

    st.write(f"• **A(4u)** = 4 x {perimetre:.2f} m = **{A_4u:.2f} cm²**")
    st.write(f"• **A(0.2% B)** = 0.2 x {B*10000:.1f} / 100 = **{A_02B:.2f} cm²**")
    st.write(f"• **Amin = sup(A(4u) ; A(0.2% B)) = {Amin_cm2:.2f} cm²**")

    Asc_cm2 = max(Ath_cm2, Amin_cm2)
    A_max_cm2 = (5.0 * (B * 10000.0)) / 100.0

    st.write(f"• **Asc = sup(Ath ; Amin) = {Asc_cm2:.2f} cm²**")

    if Asc_cm2 < A_02B or Asc_cm2 > A_max_cm2:
        st.error(f"⚠️ **تنبيه:** التسليح خارج الحدود المسموحة (يجب أن يكون بين {A_02B:.2f} cm² و {A_max_cm2:.2f} cm²).")
    else:
        st.success(f"✅ **الشرط محقق:** 0.2% B ≤ Asc ≤ 5% B ({A_02B:.2f} cm² ≤ {Asc_cm2:.2f} cm² ≤ {A_max_cm2:.2f} cm²)")

    st.divider()

    # ----------------------------------------------------
    # 5. Choix des armatures & Armatures transversales
    # ----------------------------------------------------
    st.header("5. Choix des armatures (اختيار الحديد والكانات)")
    
    col_opt1, col_opt2 = st.columns(2)

    with col_opt1:
        st.subheader("الأسيخ الطولية (Armatures Longitudinales)")
        phi_long = st.selectbox("اختر قطر السيخ (mm):", [10, 12, 14, 16, 20, 25])
        sec_unitaire = math.pi * ((phi_long / 10.0) ** 2) / 4.0
        nb_bars = math.ceil(Asc_cm2 / sec_unitaire)
        nb_bars_final = max(4, nb_bars)
        A_reel = nb_bars_final * sec_unitaire

        st.write(f"• **العدد المطلوب:** **{nb_bars_final} HA {phi_long}**")
        st.write(f"• **المقطع الفعلي الموفر A_réel = {A_reel:.2f} cm²**")

    with col_opt2:
        st.subheader("الكانات والتسليح العرضي (Armatures Transversales)")
        phi_t_min = phi_long / 3.0
        st.write(f"• **قطر الكانة Øt > ØL,max / 3 = {phi_t_min:.2f} mm**")

        a_cm = a * 100.0
        t_max1 = 15 * (phi_long / 10.0)
        t_max2 = 40.0
        t_max3 = a_cm + 10.0
        t_opt = min(t_max1, t_max2, t_max3)

        msg_esp = f"• **Espacement des cadres (t):**\n  t < min(15 ØL ; 40 cm ; a + 10 cm)\n  **t ≤ {t_opt:.1f} cm**"
        st.info(msg_esp)