# Programmer: Mia Francis, Student
# Class: ENSC 201-02 Fall 2026
# Final Project: Penalty Kick Simulation
# December 11, 2026

# Description: This file tests the following functions for penalty_kick.py for common and edge conditions as described in comments:
# -get_air_resistance
# -initial_velocities
# -time_step_z
# -time_step_x
# -time_step_y
# -stop_condition

import pytest
from penalty_kick import get_air_resistance, initial_velocities, time_step_z, time_step_x, time_step_y, stop_condition

def test_get_air_resistance():
    "Testing drag calculations from penalty_kick.py"
    assert get_air_resistance(1) == pytest.approx(2.8279125) #dry condition
    assert get_air_resistance(2) == pytest.approx(3.77093475) #wet condition
    assert get_air_resistance(3) == pytest.approx(5.0274) #windy condition
    #can't enter anything else in because of the "get_condition" function, so that is all possible scenarios

def test_initial_velocities():
    "Testing initial velocity calculations from penalty_kick.py"
    assert initial_velocities(25, 15, 5) == pytest.approx((2.104649571, 24.05625468, 6.470476)) #common case, ints and all positive
    assert initial_velocities(25, 45, 90) == pytest.approx((17.67766953, 0.0, 17.67766953)) #boundary case, vertical kick, no forward motion
    assert initial_velocities(22, 0, -5) == pytest.approx((-1.917426, 21.91628336, 0.0)) #edge case, kick on the ground with negative angle (aka pointing towards the left)

def test_time_step_z():
    "Testing z time step from penalty_kick.py"
    assert time_step_z(6.47, 0.01, 0) == pytest.approx((6.3719, 0.0642095)) #common case, first time step
    assert time_step_z(-1.0, 0.01, 5) == pytest.approx((-1.0981, 4.9895095)) #edge case, testing a negative velocity (ball falling downwards)
    assert time_step_z(-3, 0.01, 0) == pytest.approx((-3.0981, -0.0304905)) #edge case, testing a condition that will lead to a bounce later on, but making sure that a negative position can be returned in order to trigger the bounce logic in run_one_shot

def test_time_step_x():
    "Testing x time step from penalty_kick.py"
    assert time_step_x(2.10, 0.01, 1) == pytest.approx((2.10, 1.021)) #common case, typical values
    assert time_step_x(-1.91, 0.01, 1) == pytest.approx((-1.91, 0.9809)) #edge case, testing a negative velocity (going left) but a positive position, so should get a smaller position
    assert time_step_x(0, 0.01, 0) == pytest.approx((0, 0)) #edge case, testing a straight kick, no sideways movement or velocity

def test_time_step_y():
    "Testing y time step from penalty_kick.py"
    assert time_step_y(24.05, 0.01, 1, 1) == pytest.approx((23.98346088, 1.240167304)) #common case, typical values
    assert time_step_y(24.05, 0.01, 1, 3) == pytest.approx((23.93170824, 1.239908541)) #edge case, testing a windy condition, should get a slower velocity and less change in position than test 1
    assert time_step_y(0, 0.01, 1, 2) == pytest.approx((0, 1)) #edge case, if initial velocity is zero, the ball is stopped so the position doesn't change either

def test_stop_condition():
    "Testing stop conditions from penalty_kick.py"
    assert stop_condition(1, 2, 3, 24.06, 6.47, 0.9) == "not reached" #common case, normal positions and velocities, hasn't stopped or reached the goal yet
    assert stop_condition(5, 11.1, 2, 24.06, 6.47, 1.2) == "goal missed" #edge case, missed goal so had to run through two parts of the if statement but only the position x is off, not z
    assert stop_condition(3, 11.1, 2, 24.06, 6.47, 1.2) == "goal made" #common case, made goal so very first part of if statement
    assert stop_condition(3, 11.1, 5, 24.06, 6.47, 1.2) == "goal missed" #edge case, missed goal, only position z is off, not x
    assert stop_condition(1, 2, -0.1, 0.09, -0.01, 0.9) == "ball stopped" #edge case, velocity too slow
    assert stop_condition(1, 2, -0.1, 0.09, -0.01, 0) == "not reached" #edge case, velocity too slow but time is at zero so should continue running