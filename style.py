class StyleConfig:
    # Colors
    BG_COLOR = "#f4f6f9"
    PRIMARY_COLOR = "#3498db"
    SECONDARY_COLOR = "#2c3e50"
    TEXT_COLOR = "#333333"
    WHITE = "#ffffff"
    ERROR_COLOR = "#e74c3c"
    SUCCESS_COLOR = "#2ecc71"

    # Fonts
    FONT_TITLE = ("Helvetica", 24, "bold")
    FONT_HEADER = ("Helvetica", 16, "bold")
    FONT_NORMAL = ("Helvetica", 12)
    FONT_SMALL = ("Helvetica", 10)

    @staticmethod
    def setup_styles(root):
        """Apply basic styling to the root window"""
        root.configure(bg=StyleConfig.BG_COLOR)
        
    @staticmethod
    def get_button_style():
        """Returns keyword arguments for a primary button"""
        return {
            "bg": StyleConfig.PRIMARY_COLOR,
            "fg": StyleConfig.WHITE,
            "font": StyleConfig.FONT_NORMAL,
            "relief": "flat",
            "padx": 10,
            "pady": 5,
            "cursor": "hand2"
        }

    @staticmethod
    def get_secondary_button_style():
        """Returns keyword arguments for a secondary/cancel button"""
        return {
            "bg": StyleConfig.SECONDARY_COLOR,
            "fg": StyleConfig.WHITE,
            "font": StyleConfig.FONT_NORMAL,
            "relief": "flat",
            "padx": 10,
            "pady": 5,
            "cursor": "hand2"
        }

    @staticmethod
    def get_entry_style():
        """Returns keyword arguments for standard entry fields"""
        return {
            "font": StyleConfig.FONT_NORMAL,
            "relief": "solid",
            "borderwidth": 1,
            "bg": StyleConfig.WHITE
        }
        
    @staticmethod
    def get_label_style():
        """Returns keyword arguments for standard labels"""
        return {
            "font": StyleConfig.FONT_NORMAL,
            "bg": StyleConfig.BG_COLOR,
            "fg": StyleConfig.TEXT_COLOR
        }
