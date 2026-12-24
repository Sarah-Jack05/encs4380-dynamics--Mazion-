# HW2 validation checks (converted from pid_validation_py.ipynb for the web page)
# Plant: K / (tau*s + 1) with K = 1 and tau = 1 s

import numpy as np
from pyscript import document
from pid_core import simulate_pid, compute_metrics

K = 1.0
TAU = 1.0
SETPOINT = 1.0
PLANT = {"K": K, "tau": TAU}


def run_loop(Kp, Ki, t_end):
    # Same solver that P1 and P4 use, so these checks test our real simulator
    t, r, y, u = simulate_pid("first_order", PLANT, Kp, Ki, 0.0,
                              setpoint=SETPOINT, dt=0.005, t_end=t_end)
    return t, y


def show_result(check_id, text, passed):
    # Writes one row of the validation table
    document.getElementById(check_id + "_mine").innerText = text
    cell = document.getElementById(check_id + "_res")
    if passed:
        cell.innerHTML = "<span class='pass'>PASS</span>"
    else:
        cell.innerHTML = "<span class='fail'>FAIL</span>"


def check_1():
    # P only, Kp = 9: closed-loop tau = 0.1 s and steady-state error = 10 %
    t, y = run_loop(Kp=9.0, Ki=0.0, t_end=2.0)
    final_value = y[-1]
    error_percent = abs(SETPOINT - final_value) / SETPOINT * 100

    # tau is the time when the output reaches 63.2 % of its final value
    level_63 = final_value * (1 - np.exp(-1))
    tau_measured = np.interp(level_63, y, t)

    passed = abs(tau_measured - 0.1) < 0.005 and abs(error_percent - 10.0) < 0.1
    show_result("h2v1", f"τ = {tau_measured:.3f} s, error = {error_percent:.2f}%", passed)


def check_2():
    # PI, Kp = 1 and Ki = 1: wn = 1 rad/s and zeta = 1
    Kp, Ki = 1.0, 1.0
    wn = np.sqrt(K * Ki / TAU)
    zeta = (1 + K * Kp) / (2 * np.sqrt(TAU * K * Ki))

    # The simulation must agree: with zeta = 1 there is no overshoot
    t, y = run_loop(Kp, Ki, t_end=20.0)
    overshoot = compute_metrics(t, y, SETPOINT)["overshoot"]

    passed = abs(wn - 1.0) < 0.001 and abs(zeta - 1.0) < 0.001 and overshoot < 0.1
    show_result("h2v2", f"ωn = {wn:.3f} rad/s, ζ = {zeta:.3f}, overshoot = {overshoot:.2f}%", passed)


def check_3():
    # Any PI controller: zero steady-state error. We try two different ones.
    errors = []
    for Kp, Ki in [(1.0, 1.0), (2.0, 0.5)]:
        t, y = run_loop(Kp, Ki, t_end=60.0)
        errors.append(abs(SETPOINT - y[-1]) / SETPOINT * 100)

    passed = max(errors) < 0.01
    show_result("h2v3", f"errors = {errors[0]:.4f}% and {errors[1]:.4f}%", passed)


check_1()
check_2()
check_3()
