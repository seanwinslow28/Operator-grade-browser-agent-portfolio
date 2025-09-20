"""
Selector auto-repair strategies for resilient browser automation.
"""

import logging
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class SelectorStrategy:
    """A selector strategy with priority and fallback options."""

    selector: str
    strategy_type: str
    priority: int = 0
    attributes: dict[str, str] = None

    def __post_init__(self):
        if self.attributes is None:
            self.attributes = {}


class SelectorRepair:
    """
    Intelligent selector repair with multiple fallback strategies.

    Strategies:
    1. ID selector (highest priority)
    2. Data attributes (data-testid, data-cy, etc.)
    3. ARIA labels and roles
    4. Text content matching
    5. Relative positioning (near other elements)
    6. CSS class combinations
    7. XPath as last resort
    """

    def __init__(self, page: Any):
        self.page = page
        self.strategies: list[Callable] = [
            self._id_strategy,
            self._data_attr_strategy,
            self._aria_strategy,
            self._text_strategy,
            self._relative_strategy,
            self._class_strategy,
            self._xpath_strategy,
        ]

    def find_element(
        self, original_selector: str, context: dict[str, Any] | None = None
    ) -> Any | None:
        """
        Find element using multiple strategies.

        Args:
            original_selector: The selector that failed
            context: Additional context (text, attributes, etc.)

        Returns:
            Located element or None
        """
        strategies = self._generate_strategies(original_selector, context)

        for strategy in sorted(strategies, key=lambda s: s.priority, reverse=True):
            try:
                element = self.page.locator(strategy.selector)
                if element.count() == 1:
                    logger.info(
                        f"Repaired selector using {strategy.strategy_type}: {strategy.selector}"
                    )
                    return element
                elif element.count() > 1:
                    logger.debug(
                        f"Strategy {strategy.strategy_type} found {element.count()} elements"
                    )
            except Exception as e:
                logger.debug(f"Strategy {strategy.strategy_type} failed: {e}")

        return None

    def _generate_strategies(
        self, selector: str, context: dict[str, Any] | None = None
    ) -> list[SelectorStrategy]:
        """Generate all possible selector strategies."""
        strategies = []
        context = context or {}

        for strategy_func in self.strategies:
            try:
                result = strategy_func(selector, context)
                if result:
                    if isinstance(result, list):
                        strategies.extend(result)
                    else:
                        strategies.append(result)
            except Exception as e:
                logger.debug(f"Strategy generation failed: {e}")

        return strategies

    def _id_strategy(self, selector: str, context: dict[str, Any]) -> SelectorStrategy | None:
        """Try to find element by ID."""
        if context.get("id"):
            return SelectorStrategy(selector=f"#{context['id']}", strategy_type="id", priority=100)

        # Extract ID from selector if present
        id_match = re.search(r"#([\w-]+)", selector)
        if id_match:
            return SelectorStrategy(
                selector=f"#{id_match.group(1)}", strategy_type="id", priority=100
            )
        return None

    def _data_attr_strategy(self, selector: str, context: dict[str, Any]) -> list[SelectorStrategy]:
        """Find element by data attributes."""
        strategies = []
        data_attrs = ["data-testid", "data-cy", "data-test", "data-qa"]

        for attr in data_attrs:
            if context.get(attr):
                strategies.append(
                    SelectorStrategy(
                        selector=f"[{attr}='{context[attr]}']",
                        strategy_type=f"data-attr-{attr}",
                        priority=90,
                    )
                )

        # Extract from selector
        for attr in data_attrs:
            pattern = rf'\[{attr}=["\']?([\w-]+)["\']?\]'
            match = re.search(pattern, selector)
            if match:
                strategies.append(
                    SelectorStrategy(
                        selector=f"[{attr}='{match.group(1)}']",
                        strategy_type=f"data-attr-{attr}",
                        priority=90,
                    )
                )

        return strategies

    def _aria_strategy(self, selector: str, context: dict[str, Any]) -> list[SelectorStrategy]:
        """Find element by ARIA attributes."""
        strategies = []

        # ARIA label
        if context.get("aria-label"):
            strategies.append(
                SelectorStrategy(
                    selector=f"[aria-label='{context['aria-label']}']",
                    strategy_type="aria-label",
                    priority=80,
                )
            )

        # ARIA role + label
        if context.get("role") and context.get("name"):
            strategies.append(
                SelectorStrategy(
                    selector=f"{context['role']}[name='{context['name']}']",
                    strategy_type="aria-role-name",
                    priority=75,
                )
            )

        # Button with text
        if context.get("button_text"):
            strategies.append(
                SelectorStrategy(
                    selector=f"button:has-text('{context['button_text']}')",
                    strategy_type="button-text",
                    priority=70,
                )
            )

        return strategies

    def _text_strategy(self, selector: str, context: dict[str, Any]) -> list[SelectorStrategy]:
        """Find element by text content."""
        strategies = []

        if context.get("text"):
            text = context["text"]
            # Exact text match
            strategies.append(
                SelectorStrategy(selector=f"text='{text}'", strategy_type="exact-text", priority=60)
            )

            # Partial text match
            if len(text) > 10:
                partial = text[:20].strip()
                strategies.append(
                    SelectorStrategy(
                        selector=f"*:has-text('{partial}')",
                        strategy_type="partial-text",
                        priority=50,
                    )
                )

        # Extract text from selector
        text_match = re.search(r':text\(["\'](.+?)["\']', selector)
        if text_match:
            strategies.append(
                SelectorStrategy(
                    selector=f"text='{text_match.group(1)}'",
                    strategy_type="extracted-text",
                    priority=55,
                )
            )

        return strategies

    def _relative_strategy(self, selector: str, context: dict[str, Any]) -> list[SelectorStrategy]:
        """Find element relative to other elements."""
        strategies = []

        # Near label
        if context.get("label"):
            strategies.append(
                SelectorStrategy(
                    selector=f"input:near(label:has-text('{context['label']}'))",
                    strategy_type="near-label",
                    priority=65,
                )
            )

        # Following sibling
        if context.get("preceding_text"):
            strategies.append(
                SelectorStrategy(
                    selector=f"*:has-text('{context['preceding_text']}') ~ *",
                    strategy_type="following-sibling",
                    priority=45,
                )
            )

        return strategies

    def _class_strategy(self, selector: str, context: dict[str, Any]) -> list[SelectorStrategy]:
        """Find element by CSS classes."""
        strategies = []

        # Single important class
        class_match = re.search(r"\.([\w-]+)", selector)
        if class_match:
            strategies.append(
                SelectorStrategy(
                    selector=f".{class_match.group(1)}", strategy_type="single-class", priority=40
                )
            )

        # Multiple classes
        classes = re.findall(r"\.([\w-]+)", selector)
        if len(classes) > 1:
            combined = "".join(f".{cls}" for cls in classes)
            strategies.append(
                SelectorStrategy(selector=combined, strategy_type="multi-class", priority=35)
            )

        return strategies

    def _xpath_strategy(self, selector: str, context: dict[str, Any]) -> SelectorStrategy | None:
        """XPath as last resort."""
        if context.get("xpath"):
            return SelectorStrategy(
                selector=f"xpath={context['xpath']}", strategy_type="xpath", priority=10
            )

        # Convert CSS to approximate XPath
        if ">" in selector or " " in selector:
            # Complex selector, skip XPath conversion
            return None

        # Simple conversion
        if selector.startswith("#"):
            id_val = selector[1:]
            return SelectorStrategy(
                selector=f"xpath=//*[@id='{id_val}']", strategy_type="xpath-id", priority=15
            )

        return None


def repair_and_retry(
    page: Any,
    action: Callable,
    selector: str,
    context: dict[str, Any] | None = None,
    **action_kwargs,
) -> Any:
    """
    Try action with original selector, then repair if needed.

    Args:
        page: Playwright page
        action: Action to perform
        selector: Original selector
        context: Additional context for repair
        **action_kwargs: Arguments for action

    Returns:
        Result of action
    """
    try:
        # Try original selector first
        element = page.locator(selector)
        if element.count() == 1:
            return action(selector, **action_kwargs)
    except Exception as e:
        logger.debug(f"Original selector failed: {e}")

    # Try repair
    repairer = SelectorRepair(page)
    element = repairer.find_element(selector, context)

    if element:
        # Use repaired element
        return (
            element.first.click()
            if action.__name__ == "click"
            else action(element, **action_kwargs)
        )

    raise ValueError(f"Could not repair selector: {selector}")
