# SpambaseVisualizerApp.py
# Requires: wxPython, pandas, numpy, matplotlib
#
# Loads the UCI Spambase dataset (spambase.data) and shows Matplotlib plots
# in a pop-up window, driven by a small wxPython GUI.

import wx
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("WXAgg")  # play nicely with the wx event loop
import matplotlib.pyplot as plt

# Column names from the UCI spambase.names file (57 features + label)
WORD_FEATURES = [
    "make", "address", "all", "3d", "our", "over", "remove", "internet",
    "order", "mail", "receive", "will", "people", "report", "addresses",
    "free", "business", "email", "you", "credit", "your", "font", "000",
    "money", "hp", "hpl", "george", "650", "lab", "labs", "telnet", "857",
    "data", "415", "85", "technology", "1999", "parts", "pm", "direct",
    "cs", "meeting", "original", "project", "re", "edu", "table", "conference",
]
COLUMNS = (
    [f"word_freq_{w}" for w in WORD_FEATURES]
    + ["char_freq_;", "char_freq_(", "char_freq_[", "char_freq_!",
       "char_freq_$", "char_freq_#"]
    + ["capital_run_length_average", "capital_run_length_longest",
       "capital_run_length_total", "is_spam"]
)

PLOT_CHOICES = [
    "Scatter: '!' frequency vs '$' frequency",
    "Bar: avg frequency of top spam words",
    "Histogram: capital run length (log scale)",
]

TOP_WORDS = ["word_freq_free", "word_freq_money", "word_freq_remove",
             "word_freq_your", "word_freq_you", "char_freq_!", "char_freq_$"]


class SpambaseVisualizerApp(wx.Frame):
    def __init__(self, parent=None, title="Spambase Dataset Visualizer"):
        super().__init__(parent, title=title, size=(820, 520))
        self.SetMinSize((760, 480))
        self.df = None

        panel = wx.Panel(self)

        self.open_btn = wx.Button(panel, label="Open Spambase Dataset…")
        font = self.open_btn.GetFont()
        font.PointSize += 2
        self.open_btn.SetFont(font)
        self.open_btn.Bind(wx.EVT_BUTTON, self.on_open)

        self.plot_choice = wx.Choice(panel, choices=PLOT_CHOICES)
        self.plot_choice.SetSelection(0)
        self.plot_btn = wx.Button(panel, label="Show Plot")
        self.plot_btn.Disable()
        self.plot_btn.Bind(wx.EVT_BUTTON, self.on_plot)

        self.status = wx.StaticText(panel, label="No dataset loaded.")

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.AddStretchSpacer(1)
        sizer.Add(self.open_btn, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        sizer.Add(self.status, 0, wx.ALIGN_CENTER | wx.ALL, 6)
        sizer.Add(self.plot_choice, 0, wx.ALIGN_CENTER | wx.ALL, 6)
        sizer.Add(self.plot_btn, 0, wx.ALIGN_CENTER | wx.ALL, 6)
        sizer.AddStretchSpacer(2)
        panel.SetSizer(sizer)

        self.Centre()
        self.Show()

    # ---------- data loading ----------
    def load_data(self, path):
        df = pd.read_csv(path, header=None)
        if df.shape[1] != len(COLUMNS):
            raise ValueError(
                f"Expected {len(COLUMNS)} columns (57 features + label), "
                f"found {df.shape[1]}."
            )
        df.columns = COLUMNS
        df = df.apply(pd.to_numeric, errors="coerce").dropna()
        df["is_spam"] = df["is_spam"].astype(int)
        if not set(df["is_spam"].unique()).issubset({0, 1}):
            raise ValueError("Label column must contain only 0 or 1.")
        df["label"] = np.where(df["is_spam"] == 1, "Spam", "Not spam")
        return df

    def on_open(self, _evt):
        with wx.FileDialog(
            self,
            "Open Spambase file",
            wildcard="Data files (*.data;*.csv)|*.data;*.csv",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        ) as dlg:
            if dlg.ShowModal() != wx.ID_OK:
                return
            path = dlg.GetPath()
        try:
            self.df = self.load_data(path)
        except Exception as e:
            self.df = None
            self.plot_btn.Disable()
            wx.MessageBox(f"Could not load file:\n{e}", "Error",
                          wx.OK | wx.ICON_ERROR)
            return
        n_spam = int(self.df["is_spam"].sum())
        self.status.SetLabel(
            f"Loaded {len(self.df)} emails ({n_spam} spam, "
            f"{len(self.df) - n_spam} not spam)."
        )
        self.plot_btn.Enable()
        self.Layout()
        self.on_plot(None)

    # ---------- plotting ----------
    def on_plot(self, _evt):
        if self.df is None:
            return
        try:
            idx = self.plot_choice.GetSelection()
            plt.figure(figsize=(7.5, 5.0))
            if idx == 0:
                self.plot_scatter()
            elif idx == 1:
                self.plot_bar()
            else:
                self.plot_hist()
            plt.tight_layout()
            plt.savefig("HW5.png", bbox_inches="tight")  # save BEFORE show
            plt.show()
        except Exception as e:
            wx.MessageBox(f"Could not plot data:\n{e}", "Error",
                          wx.OK | wx.ICON_ERROR)

    def plot_scatter(self):
        colors = {"Not spam": "tab:blue", "Spam": "tab:red"}
        for name, sub in self.df.groupby("label"):
            plt.scatter(sub["char_freq_!"], sub["char_freq_$"], s=14,
                        alpha=0.5, label=name, color=colors[name])
        plt.title("Spambase: '!' Frequency vs '$' Frequency")
        plt.xlabel("'!' frequency (% of characters)")
        plt.ylabel("'$' frequency (% of characters)")
        plt.grid(True, linestyle="--", alpha=0.3)
        plt.legend(title="Email type", frameon=True)

    def plot_bar(self):
        means = self.df.groupby("label")[TOP_WORDS].mean().T
        x = np.arange(len(TOP_WORDS))
        w = 0.38
        plt.bar(x - w / 2, means["Not spam"], w, label="Not spam",
                color="tab:blue")
        plt.bar(x + w / 2, means["Spam"], w, label="Spam", color="tab:red")
        plt.xticks(x, [t.replace("word_freq_", "").replace("char_freq_", "")
                       for t in TOP_WORDS])
        plt.title("Spambase: Average Frequency of Selected Words/Characters")
        plt.xlabel("Word / character")
        plt.ylabel("Average frequency (%)")
        plt.grid(True, axis="y", linestyle="--", alpha=0.3)
        plt.legend(title="Email type")

    def plot_hist(self):
        col = "capital_run_length_average"
        bins = np.logspace(0, np.log10(self.df[col].max() + 1), 40)
        for name, color in [("Not spam", "tab:blue"), ("Spam", "tab:red")]:
            vals = self.df.loc[self.df["label"] == name, col]
            plt.hist(vals, bins=bins, alpha=0.6, label=name, color=color)
        plt.xscale("log")
        plt.title("Spambase: Average Capital-Letter Run Length")
        plt.xlabel("Average run length of capital letters (log scale)")
        plt.ylabel("Number of emails")
        plt.grid(True, linestyle="--", alpha=0.3)
        plt.legend(title="Email type")
