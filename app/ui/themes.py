import gradio as gr


def get_theme():
    """
    Custom light theme for KrishiSathi.
    """

    return (
        gr.themes.Soft(
            primary_hue="green",
            secondary_hue="emerald",
            neutral_hue="slate",
            radius_size="lg",
            text_size="md",
        )
        .set(
            body_background_fill="#F8FAF7",
            body_text_color="#1B4332",

            block_background_fill="#FFFFFF",
            block_border_color="#DCE8D5",

            button_primary_background_fill="#2E7D32",
            button_primary_background_fill_hover="#1B5E20",

            button_secondary_background_fill="#E8F5E9",

            input_background_fill="#FFFFFF",

            checkbox_background_color="#FFFFFF",

            slider_color="#43A047",

            link_text_color="#2E7D32",

            block_title_text_color="#2E7D32",
        )
    )