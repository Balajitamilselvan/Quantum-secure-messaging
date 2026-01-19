import matplotlib.pyplot as plt

eve_rates = [0.0, 0.1, 0.25, 0.5, 1.0]
qber_values = [0.0, 0.11, 0.25, 0.49, 0.5]
detection_prob = [0.0, 0.3, 0.7, 0.95, 1.0]

plt.figure()
plt.plot(eve_rates, qber_values, marker="o")
plt.xlabel("Eve Interception Rate")
plt.ylabel("QBER")
plt.title("QBER vs Eve Activity")
plt.grid()
plt.savefig("qber_vs_eve.png")

plt.figure()
plt.plot(eve_rates, detection_prob, marker="s", color="red")
plt.xlabel("Eve Interception Rate")
plt.ylabel("Detection Probability")
plt.title("Attack Detection Probability")
plt.grid()
plt.savefig("detection_probability.png")

plt.show()
