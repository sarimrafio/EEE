"""Category data of the revised question bank (priority table printed in the bank itself)."""
# cat: (title, priority, score, finals_of_6, incourse_of_9, asked, marks_share, [lecture numbers])
CATS = {
 '01': ('AC series–parallel circuits (Z, Y, phasor diagrams)', 1, 0.89, '6/6', '4/9', 24, '20%', [2, 1]),
 '02': ('Network analysis: mesh, nodal, superposition, Y–Δ', 1, 0.74, '6/6', '1/9', 18, '15%', [3]),
 '03': ('AC power and power-factor correction', 1, 0.64, '5/6', '3/9', 15, '10%', [2]),
 '04': ('Three-phase systems', 1, 0.63, '6/6', '0/9', 12, '9%', [8]),
 '05': ('Sinusoids and phasor fundamentals', 1, 0.61, '4/6', '4/9', 21, '12%', [1]),
 '06': ('DC circuits and transient response (RC / RL / RLC)', 2, 0.55, '4/6', '1/9', 17, '13%', [6]),
 '07': ('Network theorems: Thévenin, Norton, maximum power and more', 2, 0.55, '5/6', '0/9', 13, '9%', [4]),
 '08': ('Filters, Bode plots and frequency response', 2, 0.52, '5/6', '0/9', 10, '7%', [7]),
 '09': ('Transformers', 3, 0.32, '3/6', '0/9', 7, '5%', [5]),
}
PRIO = {1: 'Priority 1: spend most time here', 2: 'Priority 2: should do', 3: 'Priority 3: if time remains'}
SUBORDER = {  # keep the order in which sub-topics appear in the source bank (set at build time)
}
REPEATS = [
 ('×3', 'Motor power-factor correction: 400 V, 50 Hz, 31.7 A, 0.7 to 0.9 lagging', 'Final 2024 Q3(b), 2023 Q4(b), 2022 Q3(b)', '3.07'),
 ('×2', 'Three-phase Δ load: angles θ₂ and θ₃, phase currents, line currents', 'Final 2024 Q8(b), 2020 Q8(b)', '4.01'),
 ('×2', 'Input voltage from v_a = 50 sin(377t+30°) and v_b = 50 sin(377t+60°) using phasors', 'In-course 2024 #1 Q3, 2023 #1 Q1', '5.11'),
 ('×2', 'Phasor voltage across each element and phasor diagram: 100 Ω, 0.3 H, 40 μF', 'In-course 2022 #1 Q3, Final 2023 Q1(b)', '1.01'),
 ('×2', 'Power, apparent power, reactive power and power triangle: R = 6, X_L = 7, X_C = 15', 'Final 2023 Q4(a), 2022 Q3(a)', '3.01'),
 ('×2', 'Ideal 4:1 transformer: R_e, X_e, equivalent circuit, primary current, load voltage', 'Final 2023 Q5(b), 2022 Q6(b)', '9.01'),
 ('×2', 'Loss mechanisms in a transformer', 'Final 2023 Q5(a), 2022 Q6(a)', '9.T1'),
]
FAMILIES = [
 ('Phase angle, leading or lagging, between two sinusoids', 'IC22#1 Q1 · IC23#1 Q3 · IC24#1 Q1 · IC25#1 Q3 · F23 Q1(c) · F20 Q1(a)', '5.03'),
 ('Series RLC: I, V_R, V_L, V_C, power factor, power, phasor diagram', 'IC22#1 Q4 · IC24#2 Q1 · IC25#2 Q1 · F21 Q3 · F25 Q1(b)', '1.03'),
 ('Parallel capacitor for power-factor correction', 'F24 Q3(b) · F23 Q4(b) · F22 Q3(b) · F21 Q8(b) · F25 Q3(b)', '3.07'),
 ('Write the mesh equations, find the current through R₁', 'F25 Q4(a) · F24 Q4(a) · F22 Q4(a) · F20 Q5', '2.01'),
 ('Nodal analysis', 'IC22#2 Q2 · F25 Q7(b) · F24 Q4(b) · F23 Q3(b) · F22 Q4(b)', '2.08'),
 ('Superposition', 'F23 Q6(a) · F21 Q6(a) · F20 Q6(b)', '2.16'),
 ('Thévenin or Norton equivalent', 'F25 Q2(a), Q2(b) · F23 Q6(b) · F22 Q5(b), Q5(c) · F21 Q6(b) · F20 Q7(b)', '7.01'),
 ('Three-phase: angles θ₂, θ₃, phase and line currents', 'F25 Q6(b) · F24 Q8(b) · F23 Q8(b) · F22 Q8(b) · F21 Q8(c) · F20 Q8(b)', '4.02'),
 ('RC filter, R = 20 kΩ and C = 1200 pF', 'F24 Q7(a) · F23 Q7(a) · F21 Q5(b)', '8.01'),
 ('Series RLC damping: over, critical and under', 'F24 Q2(a) · F23 Q2(a)', '6.T1'),
]
