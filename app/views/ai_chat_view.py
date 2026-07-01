"""AI chat view for Mason Command Center."""

from __future__ import annotations

import threading

import customtkinter as ctk

from app.services.ai_service import AIService
from app.services.chat_service import ChatService
from app.views.base_view import BaseView
from app.widgets.card import Card


class AIChatView(BaseView):
    """Local AI assistant interface."""

    def __init__(self, master) -> None:
        super().__init__(
            master,
            title="Mason AI Chat",
            subtitle="Local-first assistant for project planning, notes, coding help, and TripZero Labs workflow.",
        )
        self.chat_service = ChatService()
        self.model_var = ctk.StringVar(value=AIService.DEFAULT_MODEL)
        self.context_enabled = ctk.BooleanVar(value=True)
        self._is_waiting = False
        self._build_chat()
        self._load_history()
        self._refresh_status()

    def _build_chat(self) -> None:
        self.body.grid_columnconfigure(0, weight=1)

        container = ctk.CTkFrame(self.body, fg_color="transparent")
        container.grid(row=1, column=0, padx=32, pady=(0, 34), sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        controls_card = Card(container, "AI controls", icon="◇", accent=self.colors["cyan"], min_height=170)
        controls_card.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        controls_card.content.grid_columnconfigure(0, weight=1)

        intro = (
            "Mason AI is built local-first. Use Ollama for real responses, or keep using the offline fallback "
            "until your local model is running."
        )
        ctk.CTkLabel(
            controls_card.content,
            text=intro,
            text_color=self.colors["text_muted"],
            anchor="w",
            wraplength=980,
            font=ctk.CTkFont(size=14),
        ).grid(row=0, column=0, columnspan=4, padx=24, pady=(4, 14), sticky="ew")

        self.status_label = ctk.CTkLabel(
            controls_card.content,
            text="Checking Ollama...",
            text_color=self.colors["warning"],
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        )
        self.status_label.grid(row=1, column=0, padx=24, pady=(0, 16), sticky="ew")

        models = AIService.available_models()
        if models:
            self.model_var.set(models[0])

        self.model_menu = ctk.CTkOptionMenu(
            controls_card.content,
            values=models,
            variable=self.model_var,
            width=220,
            height=40,
            corner_radius=12,
            fg_color=self.colors["panel_bg"],
            button_color=self.colors["primary"],
            button_hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.model_menu.grid(row=1, column=1, padx=(0, 12), pady=(0, 16), sticky="e")

        ctk.CTkCheckBox(
            controls_card.content,
            text="Use notes/projects context",
            variable=self.context_enabled,
            text_color=self.colors["text_soft"],
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            border_color=self.colors["border"],
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=1, column=2, padx=(0, 12), pady=(0, 16), sticky="e")

        ctk.CTkButton(
            controls_card.content,
            text="Refresh",
            width=100,
            height=40,
            corner_radius=12,
            fg_color=self.colors["panel_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._refresh_status,
        ).grid(row=1, column=3, padx=(0, 24), pady=(0, 16), sticky="e")

        chat_card = Card(container, "Mason assistant", icon="▣", accent=self.colors["primary"], min_height=660)
        chat_card.grid(row=1, column=0, sticky="nsew")
        chat_card.content.grid_rowconfigure(1, weight=1)
        chat_card.content.grid_columnconfigure(0, weight=1)

        quick_row = ctk.CTkFrame(chat_card.content, fg_color="transparent")
        quick_row.grid(row=0, column=0, padx=24, pady=(4, 14), sticky="ew")
        quick_row.grid_columnconfigure((0, 1, 2, 3), weight=1)
        prompts = [
            ("Plan next step", "What should I build next in Mason Command Center?"),
            ("Explain error", "Help me understand this Python error:"),
            ("Summarize notes", "Summarize my recent notes and projects."),
            ("Git checklist", "Give me a clean Git commit and push checklist."),
        ]
        for col, (label, prompt) in enumerate(prompts):
            ctk.CTkButton(
                quick_row,
                text=label,
                height=38,
                corner_radius=12,
                fg_color=self.colors["panel_bg"],
                hover_color=self.colors["primary_dim"],
                border_width=1,
                border_color=self.colors["border_soft"],
                text_color=self.colors["text_soft"],
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda text=prompt: self._insert_prompt(text),
            ).grid(row=0, column=col, padx=6, sticky="ew")

        self.chat_log = ctk.CTkTextbox(
            chat_card.content,
            corner_radius=14,
            fg_color=self.colors["panel_alt"],
            border_width=1,
            border_color=self.colors["border"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=15),
            wrap="word",
        )
        self.chat_log.grid(row=1, column=0, padx=24, pady=(0, 18), sticky="nsew")
        self.chat_log.configure(state="disabled")

        input_row = ctk.CTkFrame(chat_card.content, fg_color="transparent")
        input_row.grid(row=2, column=0, padx=24, pady=(0, 18), sticky="ew")
        input_row.grid_columnconfigure(0, weight=1)

        self.prompt_entry = ctk.CTkEntry(
            input_row,
            height=48,
            corner_radius=14,
            placeholder_text="Ask Mason something...",
            fg_color=self.colors["input_bg"],
            border_color=self.colors["border"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=15),
        )
        self.prompt_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.prompt_entry.bind("<Return>", lambda _event: self._send_message())

        self.send_button = ctk.CTkButton(
            input_row,
            text="Send",
            width=110,
            height=48,
            corner_radius=14,
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_hover"],
            text_color=self.colors["text"],
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._send_message,
        )
        self.send_button.grid(row=0, column=1, sticky="e", padx=(0, 10))

        ctk.CTkButton(
            input_row,
            text="Clear",
            width=90,
            height=48,
            corner_radius=14,
            fg_color=self.colors["panel_bg"],
            hover_color=self.colors["primary_dim"],
            border_width=1,
            border_color=self.colors["border_soft"],
            text_color=self.colors["text_soft"],
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._clear_chat,
        ).grid(row=0, column=2, sticky="e")

    def _load_history(self) -> None:
        if not self.chat_service.messages:
            self._append_message(
                "Mason",
                "Welcome back. Phase 5 is active: I can use Ollama when it is running, keep chat history, "
                "and optionally include your Mason Notes and Projects as local context.",
                "system",
                save=False,
            )
            return

        for message in self.chat_service.messages:
            label = "You" if message.role == "user" else f"Mason ({message.source})"
            self._append_message(label, message.content, message.source, save=False)

    def _refresh_status(self) -> None:
        online, status = AIService.ollama_status()
        self.status_label.configure(
            text="●  " + status,
            text_color=self.colors["green"] if online else self.colors["warning"],
        )
        models = AIService.available_models()
        self.model_menu.configure(values=models)
        if self.model_var.get() not in models:
            self.model_var.set(models[0])

    def _insert_prompt(self, prompt: str) -> None:
        self.prompt_entry.delete(0, "end")
        self.prompt_entry.insert(0, prompt)
        self.prompt_entry.focus_set()

    def _send_message(self) -> None:
        if self._is_waiting:
            return

        prompt = self.prompt_entry.get().strip()
        if not prompt:
            return

        self.prompt_entry.delete(0, "end")
        self.chat_service.add_user_message(prompt)
        self._append_message("You", prompt, "Dylan", save=False)
        self._set_waiting(True)
        self._append_message("Mason", "Thinking...", "pending", save=False)

        history = [(message.role, message.content) for message in self.chat_service.recent_messages(limit=10)]
        thread = threading.Thread(
            target=self._ask_in_background,
            args=(prompt, self.model_var.get(), self.context_enabled.get(), history),
            daemon=True,
        )
        thread.start()

    def _ask_in_background(
        self,
        prompt: str,
        model: str,
        include_context: bool,
        history: list[tuple[str, str]],
    ) -> None:
        response = AIService.ask(
            prompt,
            model=model,
            include_workspace_context=include_context,
            history=history,
        )
        self.after(0, lambda: self._receive_response(response.text, response.source))

    def _receive_response(self, text: str, source: str) -> None:
        self._remove_last_thinking_line()
        self.chat_service.add_assistant_message(text, source)
        self._append_message(f"Mason ({source})", text, source, save=False)
        self._set_waiting(False)
        self._refresh_status()

    def _set_waiting(self, waiting: bool) -> None:
        self._is_waiting = waiting
        self.send_button.configure(text="Thinking..." if waiting else "Send", state="disabled" if waiting else "normal")

    def _append_message(self, speaker: str, message: str, source: str, save: bool = False) -> None:
        if save:
            if speaker == "You":
                self.chat_service.add_user_message(message)
            else:
                self.chat_service.add_assistant_message(message, source)

        self.chat_log.configure(state="normal")
        self.chat_log.insert("end", f"{speaker}:\n")
        self.chat_log.insert("end", f"{message}\n\n")
        self.chat_log.see("end")
        self.chat_log.configure(state="disabled")

    def _remove_last_thinking_line(self) -> None:
        self.chat_log.configure(state="normal")
        content = self.chat_log.get("1.0", "end")
        marker = "Mason:\nThinking...\n\n"
        if marker in content:
            content = content.replace(marker, "", 1)
            self.chat_log.delete("1.0", "end")
            self.chat_log.insert("1.0", content.rstrip() + "\n\n")
        self.chat_log.configure(state="disabled")

    def _clear_chat(self) -> None:
        self.chat_service.clear()
        self.chat_log.configure(state="normal")
        self.chat_log.delete("1.0", "end")
        self.chat_log.configure(state="disabled")
        self._append_message("Mason", "Chat cleared. Ready when you are.", "system", save=False)
