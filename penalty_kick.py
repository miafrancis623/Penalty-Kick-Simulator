# Programmer: Mia Francis, Student
# Class: ENSC 201-02 Fall 2026
# Final Project: Soccer PKs!
# Date: December 11, 2026

# Description: 
# This simulation models a series of penalty kicks in soccer (the shots at the end of a tie game to decide who wins). The simulation asks the user about input velocities
# through asking for player data, initial angles, and air resistance conditions of the field and calculates the ball's trajectory over time. Each shot is plotted in
# graphs and an optional animation. The user can see the results as they "play" so they can change their angles to make a better kick. Then the winner is determined
# and outputted to a summary text file, and the data is outputted to a csv file.

# Functions:
# get_position: only allows user input of numbers 1 through 11 (to choose player number from each team)
# get_conditions: only allows user input of numbers 1 through 3 (to get windy, rainy, or normal conditions)
# get_angle: only allows user inputs between given angles, as determined through the type of angle in main
# get_player_name: connects the number the user inputted with the cooresponding player name for printing results
# get_velocity_argentina: connects the number the user inputted with that player's average kick velocity for calculation purposes
# get_velocity_spain: same as above, but for spain
# get_air_resistance: connects the number the user inputted for conditions to the drag coefficient and air density of that condition, and outputs drag
# initial_velocities: breaks the initial velocity given into vectors (x, y, and z) based on the initial angles
# time_step_z: calculates the next velocity and position in the z direction for one time step, with gravity but no air resistance
# time_step_x: calculates the next velocity and position in the x direction for one time step, with no air resistance for simplicity
# time_step_y: calculates the next velocity and position in the z direction for one time step, with air resistance (drag)
# stop_condition: determines if the ball has made it in the goal, made it past but missed, or slowed to a stop (or still going) and returns that condition
# run_one_shot: runs the loop of the time steps and calculations for one shot, from getting the velocity with get_velocity to stopping due to stop_condition,
#   and returns all values in a dictionary
# write_data: writes all results for each player and time step in a csv file, with velocities, positions, stop conditions, etc
# write_summary: writes a brief summary of the results for each player (initial conditions, final velocity and time, if they made it or not) and each team (final score)
# main: runs the user interaction and overall system, from getting initial values to running the shots over and over to writing the data/summary and plotting/animating
# plot_shot_trajectory: plots a 3 panel figure of a shot, with position in the xy plane (top down view), xz plane (front view), and velocity vs time
# show_shot_plot: actually displays the plot and doesn't continue the program until it closes
# show_summary_table: prints a table with the overall data for each shot, similar to what is exported to the write_summary file
# draw_team_flag: helped by copilot especially for this, draws a flag in the corner of the animation based on which team scores
# make_penalty_animation: runs animation of one shot, with a xyz plane and the ball's position vs time, as well as a flag celebration if the goal is scored

# Physics model:
# used the following equations:
#   drag = 0.5*p*V^2*C_d*A
#   V_tot = sqrt(v_x^2 + v_y^2 + v_z^2)
#   example of vectors: v_z = sin(height_angle)
#   x_f = x_i + v_i*t + 1/2*a*t^2
#   v_f = v_i + a*t
#   F = ma
# Units:
#   drag: N
#   p: kg/m^3
#   v: m/s
#   C_d: dimensionless (looked up value for this simulation)
#   A: m^2 (used area of soccer ball for this simulation)
#   angles: initially degrees, converted to radians
#   x: m
#   acceleration: m/s^2
#   F: N
#   mass: kg

# Notes:
#   Used PA7 and PA8 as guides and Copilot as a help for debugging, plotting, and animation logic



# Imports

import math
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.ticker import MaxNLocator
from matplotlib.animation import FuncAnimation
from pathlib import Path

TEAM_COLORS = {
    "Argentina": ("#43A1D5", "#D5B048"),
    "Spain": ("#8B0D11", "#FCB507"),
}

# System Input Functions

def get_position(prompt):
    """Prompt for a positive number between 1 and 11. Used for selection of players to shoot.
    
        Args:
            prompt (str): Text displayed when requesting the condition.
        
        Returns:
            number (float): Selected player number between 1 and 11. If not, error message.
        """
    while True:
        number = float(input(prompt))
        if number <= 0 or number > 11:
            print("Error: The number must be between 1 and 11.")
            continue
        return number

def get_conditions(prompt):
    """Prompt for a field-condition code from 1 to 3 between 1 and 3. Used for selection of field conditions.

    Args:
        prompt (str): Text displayed when requesting the condition.

    Returns:
        number (float): Selected field-condition code (1, 2, or 3).
    """
    while True:
        number = float(input(prompt))
        if number <= 0 or number > 3:
            print("Error: The number must be between 1 and 3.")
            continue
        return number

def get_angle(prompt, minimum, maximum):
    """Prompt for an angle within the inclusive range from minimum to maximum.

    Args:
        prompt (str): Text displayed when requesting the angle.
        minimum (float): Lowest allowed angle in degrees.
        maximum (float): Highest allowed angle in degrees.

    Returns:
        number (float): Valid angle in degrees.
    """
    while True:
        try:
            number = float(input(prompt))
        except ValueError:
            print("Error: Enter a number.")
            continue
        if number < minimum or number > maximum:
            print(f"Error: The angle must be between {minimum} and {maximum} degrees.")
            continue
        return number

# Naming/Value Functions

def get_player_name(player_number, team):
    """Look up a player's name using their team and roster number.

    Args:
        player_number (int or float): Player's roster number from 1 to 11.
        team (str): Team name, either "Argentina" or "Spain".

    Returns:
        str or None: Player's name, or None if the team or number is invalid.
    """
    argentina_players = {
        1: "E. Martinez",
        2: "G. Montiel",
        3: "C. Romero",
        4: "Li. Martinez",
        5: "N. Tagliafico",
        6: "R. De Paul",
        7: "A. Mac Allister",
        8: "E. Fernandez",
        9: "N. Gonzalez",
        10: "L. Messi",
        11: "J. Alvarez"
    }
    
    spain_players = {
        1: "U Simon",
        2: "P. Porro",
        3: "P. Cubarsi",
        4: "A. Laporte",
        5: "M. Cucurella",
        6: "Rodri",
        7: "F. Ruiz",
        8: "Lamine Yamal",
        9: "D. Olmo",
        10: "A. Baena",
        11: "M. Oyarzabal"
    }
    
    if team == "Argentina":
        return argentina_players.get(player_number, None)
    elif team == "Spain":
        return spain_players.get(player_number, None)
    else:
        return None

def get_velocity_argentina(player):
    """Return an Argentine player's initial shot speed.

    Args:
        player (int): Player number from 1 to 11.

    Returns:
        velocity_m_s (float): Initial shot speed in meters per second.
    """
    if player == 1:
        velocity = 98
    elif player == 2:
        velocity = 80
    elif player == 3:
        velocity = 93
    elif player == 4:
        velocity = 95
    elif player == 5:
        velocity = 85
    elif player == 6:
        velocity = 92
    elif player == 7:
        velocity = 103
    elif player == 8:
        velocity = 105
    elif player == 9:
        velocity = 98
    elif player == 10:
        velocity = 129
    elif player == 11:
        velocity = 110
    velocity_m_s = velocity * 1000 / 3600
    return velocity_m_s

def get_velocity_spain(player):
    """Return a Spanish player's initial shot speed.

    Args:
        player (int): Player number from 1 to 11.

    Returns:
        velocity_m_s (float): Initial shot speed in meters per second.
    """
    if player == 1:
        velocity = 98
    elif player == 2:
        velocity = 90
    elif player == 3:
        velocity = 93
    elif player == 4:
        velocity = 89
    elif player == 5:
        velocity = 95
    elif player == 6:
        velocity = 90
    elif player == 7:
        velocity = 94
    elif player == 8:
        velocity = 105
    elif player == 9:
        velocity = 104
    elif player == 10:
        velocity = 115
    elif player == 11:
        velocity = 110
    velocity_m_s = velocity * 1000 / 3600
    return velocity_m_s

# Initial Calculations

def get_air_resistance(condition):
    """Calculate the modeled air-resistance force for a field condition.

    Args:
        condition (int): Field-condition code: 1 for normal, 2 for rainy, or 3 for windy.

    Returns:
        drag (float): Air-resistance force in newtons.
    """
    # p in kg/m^3, v in m/s, drag in newtons
    # simplifying a little to assume drag force is only in z direction
    if condition == 1: #dry, normal
        V = 30
        p = 1.225
    elif condition == 2: #rain, a little wind
        V = 33
        p = 1.35
    elif condition == 3: #high wind
        V = 40
        p = 1.225
    drag = 0.5 * p * V**2 * 0.135 * 0.038 #in newtons
    return drag

def initial_velocities(initial_velocity, initial_angle_height, initial_angle_direction):
    """Resolve the initial shot speed into x, y, and z components.

    Args:
        initial_velocity (float): Total initial speed in meters per second.
        initial_angle_height (float): Elevation angle in degrees.
        initial_angle_direction (float): Sideways angle from the forward direction in degrees.

    Returns:
        tuple: Initial x, y, and z velocity components in meters per second.
    """
    #initial angle height is between ground, which is pos y axis, and the sky, intial angle direction is between pos y axis and left/right
    height_radians = math.radians(initial_angle_height)
    direction_radians = math.radians(initial_angle_direction)
    horizontal_velocity = initial_velocity * math.cos(height_radians)
    initial_velocity_z = initial_velocity * math.sin(height_radians)
    initial_velocity_x = horizontal_velocity * math.sin(direction_radians)
    initial_velocity_y = horizontal_velocity * math.cos(direction_radians)
    if math.isclose(initial_velocity_x, 0, abs_tol=1e-12):
        initial_velocity_x = 0.0
    if math.isclose(initial_velocity_y, 0, abs_tol=1e-12):
        initial_velocity_y = 0.0
    return initial_velocity_x, initial_velocity_y, initial_velocity_z

# Time Steps

def time_step_z(initial_velocity_z, time_step, initial_position):
    """Advance vertical position and velocity by one time step.

    Args:
        initial_velocity_z (float): Current vertical velocity in meters per second.
        time_step (float): Time interval in seconds.
        initial_position (float): Current vertical position in meters.

    Returns:
        tuple: Updated vertical velocity and position, in meters per second and meters.
    """
    next_position_z = initial_position + initial_velocity_z * time_step + 0.5 * -9.81 * time_step**2
    next_velocity_z = initial_velocity_z + -9.81 * time_step
    return next_velocity_z, next_position_z

def time_step_x(initial_velocity_x, time_step, initial_position):
    """Advance horizontal sideways position by one time step.

    Args:
        initial_velocity_x (float): Current x velocity in meters per second.
        time_step (float): Time interval in seconds.
        initial_position (float): Current x position in meters.

    Returns:
        tuple: Updated x velocity in meters per second and x position in meters.
    """
    next_position_x = initial_position + initial_velocity_x * time_step #no acceleration
    next_velocity_x = initial_velocity_x
    return next_velocity_x, next_position_x

def time_step_y(initial_velocity_y, time_step, initial_position, condition):
    """Advance forward position and velocity, including field-dependent drag.

    Args:
        initial_velocity_y (float): Current forward velocity in meters per second.
        time_step (float): Time interval in seconds.
        initial_position (float): Current forward position in meters.
        condition (int): Field-condition code used to calculate air resistance.

    Returns:
        tuple: Updated forward velocity in meters per second and forward position in meters.
    """
    if initial_velocity_y <= 0:
        return 0.0, initial_position
    acceleration = -get_air_resistance(condition) / 0.425 #mass of soccer ball is 0.425 kg
    next_position = initial_position + initial_velocity_y * time_step + 0.5 * acceleration * time_step**2
    next_velocity = initial_velocity_y + acceleration * time_step
    return next_velocity, next_position

# Stop Conditions

def stop_condition(position_x, position_y, position_z, velocity_y, velocity_z, time):
    """Determine whether a shot scored, missed, stopped, or is still moving.

    Args:
        position_x (float): Current sideways position in meters.
        position_y (float): Current forward position in meters.
        position_z (float): Current height in meters.
        velocity_y (float): Current forward velocity in meters per second.
        velocity_z (float): Current vertical velocity in meters per second.
        time (float): Elapsed simulation time in seconds.

    Returns:
        str: "goal made", "goal missed", "ball stopped", or "not reached".
    """
    if position_y >= 11 and abs(position_x) < 3.66 and position_z < 2.44:
        stop_reason = "goal made"
    elif position_y >= 11 and (abs(position_x) >= 3.66 or position_z >= 2.44):
        stop_reason = "goal missed"
    elif time > 0 and velocity_y <= 0.1 and abs(velocity_z) <= 0.1 and position_z <= 0:
        stop_reason = "ball stopped"
    else:
        stop_reason = "not reached"
    return stop_reason

# Take one shot, combining previous functions

def run_one_shot(team, player, condition, initial_angle_height, initial_angle_direction, time_step):
    """Simulate one player's shot until it reaches a stopping condition.

    Args:
        team (str): Team name, either "Argentina" or "Spain".
        player (int): Player number from 1 to 11.
        condition (int): Field-condition code: 1 normal, 2 rainy, or 3 windy.
        initial_angle_height (float): Initial elevation angle in degrees.
        initial_angle_direction (float): Initial sideways angle in degrees.
        time_step (float): Simulation time interval in seconds.

    Returns:
        dict: Time-series positions and velocities, final velocity, and stop reason for the shot.
    """
    time = 0.0
    if team == "Argentina":
        velocity = get_velocity_argentina(player)
    elif team == "Spain":
        velocity = get_velocity_spain(player)
    position_x = 0
    position_y = 0
    position_z = 0
    velocity_x, velocity_y, velocity_z = initial_velocities(velocity, initial_angle_height, initial_angle_direction)
    results = {"times": [time], "velocities_total": [velocity], "velocities_xs": [velocity_x], "velocities_ys": [velocity_y], "velocities_zs": [velocity_z], "position_xs": [position_x], "position_ys": [position_y], "position_zs": [position_z], "stop_reason": None}
    while stop_condition(position_x, position_y, position_z, velocity_y, velocity_z, time) == "not reached":
        velocity_z, position_z = time_step_z(velocity_z, time_step, position_z)
        restitution = 0.75 #bouncing factor for soccer ball, 75% of speed is retained after bounce
        if position_z <= 0:
            position_z = 0.0
            if velocity_z < 0:
                impact_speed = -velocity_z
                if impact_speed <= 1.0:
                    velocity_z = 0.0
                    velocity_y = 0.0
                    velocity_x = 0.0
                else:
                    velocity_z = impact_speed * restitution
            else:
                velocity_z = 0.0
        velocity_x, position_x = time_step_x(velocity_x, time_step, position_x)
        velocity_y, position_y = time_step_y(velocity_y, time_step, position_y, condition)
        velocity = math.sqrt(velocity_x**2 + velocity_y**2 + velocity_z**2)

        time += time_step
        
        results["times"].append(time)
        results["velocities_total"].append(velocity)
        results["velocities_xs"].append(velocity_x)
        results["velocities_ys"].append(velocity_y)
        results["velocities_zs"].append(velocity_z)
        results["position_xs"].append(position_x)
        results["position_ys"].append(position_y)
        results["position_zs"].append(position_z)
    results["stop_reason"] = stop_condition(position_x, position_y, position_z, velocity_y, velocity_z, time)
    results["final_velocity"] = velocity
    return results

# Write results

def write_data(filename, results, players):
    """Write each player's time-series shot data to a CSV file.

    Args:
        filename (str): Output path for the CSV file.
        results (dict): Shot results keyed by player name.
        players (dict): Player names mapped to (player number, team name).

    Returns:
        None, writes all to csv file
    """
    with open(filename, "w", newline="", encoding="utf-8") as penalty_shot_data:
        writer = csv.writer(penalty_shot_data)
        for player, (_, player_team) in players.items():
            player_results = results[player]
            writer.writerow([f"Player: {player}, Team: {player_team}, Stop Reason: {player_results['stop_reason']}"])
            writer.writerow(["time (s) ", "velocity_total (m/s) ", "velocity_x (m/s) ", "velocity_y (m/s) ", "velocity_z (m/s) ", "position_x (m) ", "position_y (m) ", "position_z (m) "])
            for index in range(len(player_results["times"])):
                writer.writerow([f'{player_results["times"][index]:.6f}', f'{player_results["velocities_total"][index]:.6f}', f'{player_results["velocities_xs"][index]:.6f}', f'{player_results["velocities_ys"][index]:.6f}', f'{player_results["velocities_zs"][index]:.6f}', f'{player_results["position_xs"][index]:.6f}', f'{player_results["position_ys"][index]:.6f}', f'{player_results["position_zs"][index]:.6f}', ])

def write_summary(filename, results, initial_inputs, players):
    """Write the shot outcomes and final score to a text file.

    Args:
        filename (str): Output path for the summary text file.
        results (dict): Per-player shot results and score snapshots.
        initial_inputs (dict): Field-condition label and final team scores.
        players (dict): Player names mapped to player number and team.

    Returns:
        None, writes all to text file
    """
    with open(filename, "w", encoding="utf-8") as penalty_kick_summary:
        penalty_kick_summary.write("Penalty Kick Summary\n")
        penalty_kick_summary.write(f"Field conditions: {initial_inputs['conditions']}\n\n")
        for i, player in enumerate(players, start=1):
            player_results = results[player]
            initial_velocity = player_results["velocities_total"][0]
            final_velocity = player_results["velocities_total"][-1]
            final_time = player_results["times"][-1]
            score_before = player_results["score_before"]
            score_after = player_results["score_after"]
            penalty_kick_summary.write(
                f"{i}: {player} ({player_results['team']})\n"
                f"  Initial velocity: {initial_velocity:.2f} m/s\n"
                f"  Initial angles: up {player_results['initial_angle_up']:.2f} degrees, "
                f"sideways {player_results['initial_angle_sideways']:.2f} degrees\n"
                f"  Final velocity: {final_velocity:.2f} m/s at {final_time:.2f} s\n"
                f"  Stop reason: {player_results['stop_reason']}\n"
                f"  Penalty score before: Argentina {score_before['Argentina']} - Spain {score_before['Spain']}\n"
                f"  Penalty score after: Argentina {score_after['Argentina']} - Spain {score_after['Spain']}\n"
            )
        penalty_kick_summary.write("\nFinal Score:\n")
        penalty_kick_summary.write(f"   Argentina: {initial_inputs['score_a']}\n")
        penalty_kick_summary.write(f"   Spain: {initial_inputs['score_s']}\n")
        if initial_inputs['score_a'] > initial_inputs['score_s']:
            penalty_kick_summary.write("Winner: Argentina!\n")
        elif initial_inputs['score_a'] < initial_inputs['score_s']:
            penalty_kick_summary.write("Winner: Spain!\n")
        else:
            penalty_kick_summary.write("It's a tie!\n")
        penalty_kick_summary.write("See all details of velocities and positions for each player in penalty_shot_data.csv\n")

# Run Simulation

def main():
    """Collect game inputs, simulate each shot, and display results.

    Returns:
        int or None: Returns 0 if the user declines to start; otherwise, returns None after writing the output files and displaying the summary.
    """
    print("Welcome to the 121st minute of the championship World Cup game! Argentina is playing Spain and the score is tied 1-1, it is time to go into PKs!")
    print("You are going to take turns as a coach for each team to pick which players will take the PKs, based on the given data.")
    start = input("Are you ready?? Y/N: ").strip().upper()
    if start != "Y":
        print("Why not? Try the simulation again. :)")
        return 0
    print("Awesome! Let's start with Argentina. The following are their top 11 players and their average shot velocity.")
    print("(1) E. Martinez, Goalkeeper, Velocity: 98 km/hr        (2) G. Montiel, Right Defender, Velocity: 80 km/hr       (3) C. Romero, Center Defender, Velocity: 93 km/hr")
    print("(4) Li. Martinez, Center Defender, Velocity: 95 km/hr  (5) N. Tagliafico, Left Defender, Velocity: 85 km/hr     (6) R. De Paul, Outside Mid, Velocity: 92 km/hr")
    print("(7) A. Mac Allister, Center Mid, Velocity: 103 km/hr   (8) E. Fernandez, Center Mid, Velocity: 105 km/hr        (9) N. Gonzalez, Outside Mid, Velocity: 98 km/hr")
    print("(10) L. Messi, Forward, Velocity: 129 km/hr            (11) J. Alvarez, Forward, Velocity: 110 km/hr")
    print("Please enter your top 5 choices here: ")
    first_a = get_position("First: ")
    second_a = get_position("Second: ")
    third_a = get_position("Third: ")
    fourth_a = get_position("Fourth: ")
    fifth_a = get_position("Fifth: ")
    print("Great picks! Next, let's look at Spain.")
    print("(1) U Simon, Goalkeeper, Velocity: 98 km/hr          (2) P. Porro, Right Defender, Velocity: 90 km/hr            (3) P. Cubarsi, Center Defender, Velocity: 93 km/hr")
    print("(4) A. Laporte, Center Defender, Velocity: 89 km/hr  (5) M. Cucurella, Left Defender, Velocity: 95 km/hr         (6) Rodri, Right Defending Mid, Velocity: 90 km/hr")
    print("(7) F. Ruiz, Left Defending Mid, Velocity: 94 km/hr  (8) Lamine Yamal, Right Attacking Mid, Velocity: 105 km/hr  (9) D. Olmo, Center Attacking Mid, Velocity: 104 km/hr")
    print("(10) A. Baena, Left Attacking Mid, Velocity: 115 km/hr   (11) M. Oyarzabal, Forward, Velocity: 110 km/hr")
    print("Please enter your top 5 choices here: ")
    first_s = get_position("First: ")
    second_s = get_position("Second: ")
    third_s = get_position("Third: ")
    fourth_s = get_position("Fourth: ")
    fifth_s = get_position("Fifth: ")
    print("Great picks! One more question, what are the conditions of the field? 1=normal, 2=rainy, 3=windy")
    condition = get_conditions("Condition: ")
    print()
    print("Sounds good! Now let's see how they do. Let's start with the first shot!")
    print("You get to enter the initial angles for each shot, and the simulation will show you the trajectory of the ball and whether it goes in or not. To continue after one shot, close the window of the graph. Good luck!")
    print()
    players = {
        get_player_name(first_a, "Argentina"): (first_a, "Argentina"),
        get_player_name(first_s, "Spain"): (first_s, "Spain"),
        get_player_name(second_a, "Argentina"): (second_a, "Argentina"),
        get_player_name(second_s, "Spain"): (second_s, "Spain"),
        get_player_name(third_a, "Argentina"): (third_a, "Argentina"),
        get_player_name(third_s, "Spain"): (third_s, "Spain"),
        get_player_name(fourth_a, "Argentina"): (fourth_a, "Argentina"),
        get_player_name(fourth_s, "Spain"): (fourth_s, "Spain"),
        get_player_name(fifth_a, "Argentina"): (fifth_a, "Argentina"),
        get_player_name(fifth_s, "Spain"): (fifth_s, "Spain")
    }

    time_step = 0.01
    condition_name = {1: "normal", 2: "rainy", 3: "windy"}[condition]
    shot_results = {}
    score_a = 0
    score_s = 0
    for player, (player_number, player_team) in players.items():
        print(f"Now it is {player_team}'s turn! {player} is shooting.")
        initial_angle_height = get_angle(f"What is the initial angle height (between the ground and the sky) for {player}? (0 to 90 degrees): ", 0, 90)
        initial_angle_direction = get_angle(f"What is the initial angle direction (between the left and right of the goal, 0 degrees is straight on) for {player}? (-180 to 180 degrees): ", -180, 180)
        score_before = {"Argentina": score_a, "Spain": score_s}
        shot_results[player] = run_one_shot(player_team, player_number, condition, initial_angle_height, initial_angle_direction, time_step)
        shot_results[player]["team"] = player_team
        shot_results[player]["initial_angle_up"] = initial_angle_height
        shot_results[player]["initial_angle_sideways"] = initial_angle_direction
        shot_results[player]["time_step"] = time_step
        shot_results[player]["field_conditions"] = condition_name
        shot_results[player]["score_before"] = score_before
        if shot_results[player]["stop_reason"] == "goal made":
            print(f"Golazooo! {player} scored for {player_team}!")
            if player_team == "Argentina":
                score_a += 1
            if player_team == "Spain":
                score_s += 1
            print(f"Current score: Argentina {score_a} - Spain {score_s}")
        elif shot_results[player]["stop_reason"] == "goal missed":
            print(f"Missed! {player} did not score for {player_team}.")
            print(f"Current score: Argentina {score_a} - Spain {score_s}")
        else:
            print(f"Ball stopped! (too much bouncing or too slow) {player} did not score for {player_team}.")
            print(f"Current score: Argentina {score_a} - Spain {score_s}")
        print("Here's the trajectory of the shot. Close the figure to continue once you're done analyzing. :)")
        shot_results[player]["score_after"] = {"Argentina": score_a, "Spain": score_s}
        show_shot_plot(player, shot_results[player])
        animation = make_penalty_animation(player, shot_results[player], close_figure=False)
        plt.show()
        print()
    output_folder = Path(__file__).resolve().parent
    write_data(output_folder / "penalty_shot_data.csv", shot_results, players)
    write_summary(
        output_folder / "penalty_kick_summary.txt",
        shot_results,
        {"conditions": condition_name, "score_a": score_a, "score_s": score_s},
        players,
    )
    show_summary_table(shot_results)

    print()
    print("What a game!! Check who won and the summary at penalty_kick_summary.txt, and find the data at penalty_shot_data.csv.")
    print()
    print()

# Plotting and tables

def plot_shot_trajectory(player, results):
    """Plot a shot's top-down path, front view, and velocity over time.

    Args:
        player (str): Player name shown in the figure title.
        results (dict): Shot positions, velocities, team, field, and outcome.

    Returns:
        matplotlib.figure.Figure: Figure containing the three shot panels.
    """
    position_x = np.asarray(results["position_xs"], dtype=float)
    position_y = np.asarray(results["position_ys"], dtype=float)
    position_z = np.asarray(results["position_zs"], dtype=float)
    times = np.asarray(results["times"], dtype=float)
    velocities = np.asarray(results["velocities_total"], dtype=float)
    path_color, point_color = TEAM_COLORS[results["team"]]
    shot_scored = results["stop_reason"] == "goal made"
    end_marker = "o" if shot_scored else "x"
    end_label = "End" if shot_scored else "Missed shot"

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle(
        f"{player} ({results['team']}) | {results['field_conditions']} field | "
        f"{results['stop_reason']}",
        fontsize=12,
        fontweight="bold",
    )

    axes[0].plot(position_x, position_y, color=path_color, label="Ball path", zorder=3)
    axes[0].scatter(
        position_x[0], position_y[0], color=point_color,
        edgecolors=path_color, label="Start", zorder=4,
    )
    axes[0].plot(
        position_x[-1], position_y[-1], marker=end_marker, linestyle="None",
        color=point_color, markersize=8, markeredgewidth=2,
        label=end_label, zorder=4,
    )
    axes[0].plot([-3.66, 3.66], [11, 11], color="#333333", label="Goal line", zorder=2)
    y_min, y_max = axes[0].get_ylim()
    goal_line_fraction = (11 - y_min) / (y_max - y_min)
    for goal_post_x in (-3.66, 3.66):
        axes[0].axvline(
            goal_post_x,
            ymin=goal_line_fraction,
            ymax=1,
            color="#333333",
            zorder=2,
        )
    axes[0].set_xlabel("x position (m)")
    axes[0].set_ylabel("y position (m)")
    axes[0].set_title("(a) Top-down view (x-y)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()
    axes[0].set_aspect("equal", adjustable="datalim")

    axes[1].plot(position_x, position_z, color=path_color, label="Ball path", zorder=3)
    axes[1].scatter(
        position_x[0], position_z[0], color=point_color,
        edgecolors=path_color, label="Start", zorder=4,
    )
    axes[1].plot(
        position_x[-1], position_z[-1], marker=end_marker, linestyle="None",
        color=point_color, markersize=8, markeredgewidth=2,
        label=end_label, zorder=4,
    )
    axes[1].plot(
        [-3.66, 3.66, 3.66, -3.66, -3.66],
        [0, 0, 2.44, 2.44, 0],
        color="#333333",
        label="Goal mouth",
        zorder=2,
    )
    axes[1].set_xlabel("x position (m)")
    axes[1].set_ylabel("z position (m)")
    axes[1].set_title("(b) Front view (x-z)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()
    axes[1].set_aspect("equal", adjustable="datalim")

    axes[2].plot(times, velocities, color=path_color, label="Total velocity", zorder=3)
    axes[2].scatter(
        times[0], velocities[0], color=point_color,
        edgecolors=path_color, label="Start", zorder=4,
    )
    axes[2].plot(
        times[-1], velocities[-1], marker=end_marker, linestyle="None",
        color=point_color, markersize=8, markeredgewidth=2,
        label=end_label, zorder=4,
    )
    axes[2].set_xlabel("Time (s)")
    axes[2].set_ylabel("Total velocity (m/s)")
    axes[2].set_title("(c) Total velocity vs. time")
    axes[2].set_xlim(left=0)
    axes[2].set_ylim(bottom=0)
    axes[2].xaxis.set_major_locator(MaxNLocator(nbins=8, min_n_ticks=5))
    axes[2].yaxis.set_major_locator(MaxNLocator(nbins=8, min_n_ticks=5))
    axes[2].grid(True, alpha=0.3)
    axes[2].legend()

    fig.tight_layout()
    return fig


def show_shot_plot(player, results):
    """Display one shot's figure and wait for it to be closed.

    Args:
        player (str): Player name shown in the figure title.
        results (dict): Shot results passed to the plotting function.

    Returns:
        None, opens tab of plot
    """
    figure = plot_shot_trajectory(player, results)
    plt.show(block=True)
    plt.close(figure)


def show_summary_table(shot_results):
    """Print a table summarizing each shot and the penalty score.

    Args:
        shot_results (dict): Shot results keyed by player name.

    Returns:
        None, prints table to terminal
    """
    rows = [
        "| Shot | Player | Team | Field | Time step (s) | Initial speed (m/s) | Up angle (deg) | "
        "Side angle (deg) | Final speed (m/s) | Final time (s) | Stop reason | "
        "Penalty score before | Penalty score after |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for shot_number, (player, result) in enumerate(shot_results.items(), start=1):
        score_before = result["score_before"]
        score_after = result["score_after"]
        rows.append(
            f"| {shot_number} | {player} | {result['team']} | {result['field_conditions']} | "
            f"{result['time_step']:.2f} | "
            f"{result['velocities_total'][0]:.2f} | {result['initial_angle_up']:.1f} | "
            f"{result['initial_angle_sideways']:.1f} | {result['velocities_total'][-1]:.2f} | "
            f"{result['times'][-1]:.2f} | {result['stop_reason']} | "
            f"Argentina {score_before['Argentina']} - Spain {score_before['Spain']} | "
            f"Argentina {score_after['Argentina']} - Spain {score_after['Spain']} |"
        )
    table = "\n".join(rows)
    
    try:
        from IPython.display import Markdown, display
    except ModuleNotFoundError as error:
        if error.name != "IPython":
            raise
        print(table)
    else:
        display(Markdown(table))

# Animation!

def _draw_team_flag(figure, team):
    """Draw a small team flag in the animation's upper-right corner."""
    flag_ax = figure.add_axes([0.75, 0.77, 0.12, 0.1], zorder=10)
    flag_ax.set_xlim(0, 3)
    flag_ax.set_ylim(0, 2)
    flag_ax.set_aspect("equal", adjustable="box")
    flag_ax.set_axis_off()

    if team == "Argentina":
        flag_ax.add_patch(Rectangle((0, 4 / 3), 3, 2 / 3, color="#74ACDF"))
        flag_ax.add_patch(Rectangle((0, 2 / 3), 3, 2 / 3, color="white"))
        flag_ax.add_patch(Rectangle((0, 0), 3, 2 / 3, color="#74ACDF"))
        for angle in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            flag_ax.plot(
                [1.5 + 0.16 * np.cos(angle), 1.5 + 0.23 * np.cos(angle)],
                [1 + 0.16 * np.sin(angle), 1 + 0.23 * np.sin(angle)],
                color="#F6B40E",
                linewidth=1,
            )
        flag_ax.add_patch(Circle((1.5, 1), 0.14, color="#F6B40E"))
    elif team == "Spain":
        flag_ax.add_patch(Rectangle((0, 1.5), 3, 0.5, color="#AA151B"))
        flag_ax.add_patch(Rectangle((0, 0.5), 3, 1, color="#F1BF00"))
        flag_ax.add_patch(Rectangle((0, 0), 3, 0.5, color="#AA151B"))
        flag_ax.add_patch(
            Rectangle((0.83, 0.75), 0.4, 0.52, facecolor="#F1BF00", edgecolor="#AA151B", linewidth=0.7)
        )
        flag_ax.add_patch(Rectangle((0.88, 0.83), 0.13, 0.17, color="#AA151B"))
        flag_ax.add_patch(Rectangle((1.05, 0.83), 0.13, 0.17, color="white"))
        flag_ax.add_patch(Rectangle((0.88, 1.02), 0.13, 0.17, color="white"))
        flag_ax.add_patch(Rectangle((1.05, 1.02), 0.13, 0.17, color="#AA151B"))
        flag_ax.add_patch(
            Rectangle((0.94, 1.29), 0.18, 0.07, facecolor="#F1BF00", edgecolor="#AA151B", linewidth=0.6)
        )

    flag_ax.add_patch(
        Rectangle((0, 0), 3, 2, fill=False, edgecolor="#333333", linewidth=0.7)
    )
    flag_ax.set_visible(False)
    return flag_ax

def make_penalty_animation(player, results, target_frames=150, close_figure=True):
    """Build a 3D FuncAnimation of one penalty kick.

    The animation shows the ball's path toward the goal, elapsed time, speed, and the number of goals scored.

    Args:
        player (str): Player name shown in the figure title.
        results (dict): Time-series results returned by ``run_one_shot``.
        target_frames (int): Approximate maximum number of animation frames.
        close_figure (bool): Close the figure for notebook display when True.

    Returns:
        matplotlib.animation.FuncAnimation: Animation of the penalty shot.
    """
    times = np.asarray(results["times"], dtype=float)
    position_x = np.asarray(results["position_xs"], dtype=float)
    position_y = np.asarray(results["position_ys"], dtype=float)
    position_z = np.asarray(results["position_zs"], dtype=float)
    velocities = np.asarray(results["velocities_total"], dtype=float)

    if not len(times) or not (
        len(times) == len(position_x) == len(position_y)
        == len(position_z) == len(velocities)
    ):
        raise ValueError("Shot time, position, and velocity data must have equal non-zero lengths.")
    if target_frames < 1:
        raise ValueError("target_frames must be at least 1.")

    frame_indices = np.linspace(
        0, len(times) - 1, min(len(times), target_frames), dtype=int
    )

    x_limit = max(float(np.abs(position_x).max()), 3.66) + 1
    y_limit = max(float(position_y.max()), 11.0) + 1
    z_limit = max(float(position_z.max()), 2.44) * 1.15

    fig = plt.figure(figsize=(8, 6), dpi=80)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_xlim(-x_limit, x_limit)
    ax.set_ylim(-0.5, y_limit)
    ax.set_zlim(0, z_limit)
    ax.set_xlabel("Sideways position (m)")
    ax.set_ylabel("Forward position (m)")
    ax.set_zlabel("Height (m)")
    team = results.get("team", "")
    title = f"{player} ({team})" if team else player
    ax.set_title(f"{title}: penalty kick - {results['stop_reason']}")

    field_x = 4.5
    ax.plot(
        [-field_x, field_x, field_x, -field_x, -field_x],
        [0, 0, y_limit, y_limit, 0],
        [0, 0, 0, 0, 0],
        color="#6B9B68",
        alpha=0.6,
    )
    ax.plot([0, 0], [0, y_limit], [0, 0], color="#6B9B68", alpha=0.4)
    ax.plot([-3.66, 3.66], [11, 11], [0, 0], color="#333333", linewidth=2)
    ax.plot([-3.66, -3.66], [11, 11], [0, 2.44], color="#333333", linewidth=2)
    ax.plot([3.66, 3.66], [11, 11], [0, 2.44], color="#333333", linewidth=2)
    ax.plot([-3.66, 3.66], [11, 11], [2.44, 2.44], color="#333333", linewidth=2)
    net_y = 11.4
    net_color = "#343A3F"
    for net_x in np.linspace(-3.66, 3.66, 9):
        ax.plot(
            [net_x, net_x], [net_y, net_y], [0, 2.44],
            color=net_color, alpha=0.7, linewidth=0.7,
        )
    for net_z in np.linspace(0, 2.44, 7):
        ax.plot(
            [-3.66, 3.66], [net_y, net_y], [net_z, net_z],
            color=net_color, alpha=0.7, linewidth=0.7,
        )
    for net_x in (-3.66, 3.66):
        for net_z in (0, 2.44):
            ax.plot(
                [net_x, net_x], [11, net_y], [net_z, net_z],
                color=net_color, alpha=0.7, linewidth=0.7,
            )
    ax.view_init(elev=20, azim=-60)

    path_color, point_color = TEAM_COLORS.get(
        team, TEAM_COLORS["Argentina"]
    )
    shot_scored = results["stop_reason"] == "goal made"
    trail, = ax.plot([], [], [], color=path_color, alpha=0.7, linewidth=1.5)
    ball, = ax.plot(
        [], [], [], "o", color=point_color, markersize=8, markeredgewidth=2
    )
    flag = (
        _draw_team_flag(fig, team)
        if shot_scored and team in TEAM_COLORS
        else None
    )
    info_text = ax.text2D(
        0.02,
        0.96,
        "",
        transform=ax.transAxes,
        va="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
    )

    def update(frame):
        trail.set_data_3d(
            position_x[:frame + 1],
            position_y[:frame + 1],
            position_z[:frame + 1],
        )
        ball.set_data_3d(
            [position_x[frame]],
            [position_y[frame]],
            [position_z[frame]],
        )
        ball.set_marker(
            "x" if frame == frame_indices[-1] and not shot_scored else "o"
        )
        if flag is not None:
            flag.set_visible(frame == frame_indices[-1])
        goal_made_count = int(shot_scored and frame == frame_indices[-1])
        info_text.set_text(
            f"Time: {times[frame]:.2f} s\n"
            f"Speed: {velocities[frame]:.2f} m/s\n"
            f"Goals: {goal_made_count}"
        )
        return trail, ball, info_text

    anim = FuncAnimation(
        fig,
        update,
        frames=frame_indices,
        interval=40,
        blit=False,
        repeat_delay=5000,
    )
    if close_figure:
        plt.close(fig)
    return anim

if __name__ == "__main__":
    main()