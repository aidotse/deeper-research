"""The bibliography cut of `deeper_research/fulltext.py`: where it starts and ends in PDF text, in several styles."""

from deeper_research.fulltext import drop_bibliography

BODY = [f"Body sentence {i} of the paper, which cites earlier work (Smith et al., 2021) in passing." for i in range(30)]


def ieee(n: int) -> list[str]:
    """`n` entries in IEEE style, two lines each, with no year that ends a sentence."""
    out = []
    for i in range(n):
        out += [
            f"D. Author{i} and E. Other, “A study of thing {i},” in Advances in Neural Information",
            f"Processing Systems, vol. {i + 1}, 2020, pp. {i}–{i + 9}. [Online]. A vailable: http://x.org/{i}",
        ]
    return out


def natbib(n: int) -> list[str]:
    """`n` entries in natbib style, each with a long author list over several lines that carry no mark."""
    out = []
    for i in range(n):
        out += [
            f"Ann Author{i}, Bob Brown, Carl Cole, Dan Dunn, Eve Eng, Fay Fox, Gus Gray, Hal Hill, Ian Ivy,",
            "Jan Jones, Kim Kay, Lee Lu, Max Moe, Ned Ng, Oli Orr, Pat Poe, Quinn Qi, Ray Roe, Sam Su,",
            "Tom Tu, Uma Ure, Val Vo, Wes Wu, Xi Xu, Yan Yu, and Zoe Zu. On the opportunities and risks of",
            f"foundation models, part {i}. arXiv preprint arXiv:2108.0{i:04d}, 2021.",
        ]
    return out


def appendix_body(n: int) -> list[str]:
    """An appendix's sentences, each ending on an author-year citation, which is not a reference mark."""
    return [f"The appendix argues point {i} at some length here (Wakefield, 2013)." for i in range(n)]


def cut(lines: list[str]) -> tuple[list[str], str]:
    """The lines drop_bibliography keeps, and its note."""
    text, note = drop_bibliography("\n".join(lines))
    return text.split("\n"), note


def test_ieee_list_with_a_lettered_appendix() -> None:
    """An IEEE-style list is found by its `[Online]`, `vol.` and `pp.`, and ends at an appendix headed by letter."""
    head = "A PLE as Bayesian and Frequentest Estimation"
    kept, note = cut([*BODY, "References", *ieee(20), head, *appendix_body(30)])
    assert kept[: len(BODY)] == BODY
    assert kept[len(BODY)] == "[bibliography removed]"
    assert kept[len(BODY) + 1] == head
    assert note == f"bibliography cut, lines 31-71; kept from {head!r}"


def test_long_author_lists_do_not_end_the_list() -> None:
    """Lines of a long author list carry no mark, but do not end the list: the cut reaches the appendix."""
    kept, note = cut([*BODY, "References", *natbib(10), "[page 14]", "A Appendix", *appendix_body(30)])
    assert kept[len(BODY) :][:3] == ["[bibliography removed]", "[page 14]", "A Appendix"]
    assert "kept from 'A Appendix'" in note


def test_a_wrapped_title_is_not_a_heading() -> None:
    """A title line in an entry that reads like a lettered heading does not end the cut, since a list follows it."""
    entries = ieee(4) + ["J. Doe, “", "A Simple Framework for Contrastive Learning", "”, 2020."] + ieee(20)
    kept, _ = cut([*BODY, "References", *entries, "B Proofs", *appendix_body(30)])
    assert "A Simple Framework for Contrastive Learning" not in kept
    assert kept[len(BODY) + 1] == "B Proofs"


def test_no_heading_cuts_only_the_list() -> None:
    """With no appendix heading, the cut ends after the list's last entry, keeps what follows, and asks for a check."""
    after = appendix_body(30)
    kept, note = cut([*BODY, "References", *ieee(20), *after])
    assert kept == [*BODY, "[bibliography removed]", *after]
    assert note.startswith("bibliography cut, lines 31-71, to its last entry: no appendix heading follows")
    assert "check by hand that only the list was cut" in note


def test_a_list_that_ends_the_text() -> None:
    """A list followed by nothing but a page number ends the text; with no heading, the note still asks for a check."""
    kept, note = cut([*BODY, "References", *ieee(20), "12", ""])
    assert kept[len(BODY)] == "[bibliography removed]"
    assert note.endswith("check by hand that only the list was cut; it ends the text")


def test_a_running_head_on_the_last_reference_page_is_not_a_heading() -> None:
    """A running head that reads like a lettered heading, at the top of the list's last page, does not end the cut."""
    head = "A Tale of Tails: Model Collapse as a Change of Scaling Laws"
    entries = ieee(20) + ["14", "", "[page 15]", head] + ieee(2) + ["15", "", "[page 16]", head]
    kept, note = cut([*BODY, "References", *entries, "A. Prior Work", *appendix_body(30)])
    # The head on the appendix's first page has prose after it, so the cut ends there, which loses nothing.
    assert kept[len(BODY) + 1 : len(BODY) + 5] == ["[page 15]", "[page 16]", head, "A. Prior Work"]
    assert f"kept from {head!r}" in note


def test_a_wrapped_title_in_the_last_entries_is_not_a_heading() -> None:
    """A Title Case title wrapped onto its own line in the second-to-last entry does not end the cut early."""
    tail = [
        "Zed Zulu and Yan Yu.",
        "A Theory of Model Collapse in Recursive Training",
        "of Generative Models.",
        "In Advances in Neural Information Processing Systems, 2024.",
        "Wim Wu. Self-consuming loops, 2023.",
    ]
    kept, _ = cut([*BODY, "References", *natbib(10), *tail, "A Proofs", *appendix_body(30)])
    assert kept[len(BODY) : len(BODY) + 2] == ["[bibliography removed]", "A Proofs"]


def test_a_line_with_a_sentence_break_is_not_a_heading() -> None:
    """An entry's line with a full stop inside, as "A. Website. The model card", is not taken for a heading."""
    entry = ["A. Website. The model card for some system"] + [f"describes item {i} of the data" for i in range(9)]
    _, note = cut([*BODY, "References", *ieee(10), *entry, *ieee(10), *appendix_body(30)])
    assert "check by hand" in note


def test_narrative_citations_do_not_reject_a_heading() -> None:
    """Sentences ending on "Author et al. (2023)." are not reference marks, so the heading after the list ends it."""
    related = [f"Prior work by Author{i} et al. (2023). It is discussed in line {i}." for i in range(30)]
    kept, note = cut([*BODY, "References", *natbib(10), "A Related Work", *related])
    assert kept[len(BODY) + 1 : len(BODY) + 3] == ["A Related Work", related[0]]
    assert "kept from 'A Related Work'" in note


def test_a_heading_repeated_on_a_continuation_page_starts_no_second_cut() -> None:
    """A references heading repeated at the top of the list's next page is inside the first cut, which passes it."""
    entries = ieee(12) + ["15", "", "[page 16]", "References"] + ieee(10)
    kept, note = cut([*BODY, "References", *entries, "A Proofs", *appendix_body(30)])
    assert kept[len(BODY) : len(BODY) + 3] == ["[bibliography removed]", "[page 16]", "A Proofs"]
    assert note.count("bibliography cut") == 1


def test_an_appendix_with_its_own_references_loses_both_lists() -> None:
    """Each list a references heading introduces is cut, the main list as much as an appendix's own."""
    proofs = appendix_body(30)
    kept, note = cut([*BODY, "References", *ieee(20), "A Proofs", *proofs, "References", *ieee(10)])
    assert kept == [*BODY, "[bibliography removed]", "A Proofs", *proofs, "[bibliography removed]"]
    assert note.count("bibliography cut") == 2


def test_a_later_appendix_heading_does_not_take_an_unheaded_first_one() -> None:
    """A heading far past the list's end is not its end: the cut stops at the list, and the first appendix stays."""
    first = appendix_body(60)
    kept, _ = cut([*BODY, "References", *ieee(20), *first, "Appendix B", *appendix_body(5)])
    assert kept[len(BODY) + 1 : len(BODY) + 1 + len(first)] == first


def test_page_markers_inside_the_cut_are_kept() -> None:
    """Page markers inside the cut stay, so that the pages after it keep their numbers."""
    entries = ieee(10) + ["11", "", "[page 12]"] + ieee(10)
    kept, _ = cut([*BODY, "References", *entries, "A Proofs", *appendix_body(30)])
    assert kept[len(BODY) : len(BODY) + 3] == ["[bibliography removed]", "[page 12]", "A Proofs"]


def test_a_references_line_with_no_list_is_not_cut() -> None:
    """A line reading "References" that no list follows is body text: nothing is cut."""
    lines = [*BODY, "References", *appendix_body(40)]
    kept, note = cut(lines)
    assert kept == lines
    assert note == "no bibliography heading found, nothing cut"


def test_an_acl_title_after_the_year_is_not_a_heading() -> None:
    """In ACL style the year comes before the title, so the title of the last entry is followed by its venue's marks."""
    entries = []
    for i in range(10):
        entries += [
            f"Ann Author{i} and Bob Brown. 2021. A study of",
            "something in sentence case for the title. In",
            "Proceedings of the 2021 Conference on Empirical Methods",
            "in Natural Language Processing, pages 1–10.",
        ]
    tail = [
        "Zoe Zu and Yan Yu. 2023.",
        "A Survey of Hallucination in Natural Language",
        "Generation. ACM Computing Surveys, 55(12):1–38.",
    ]
    kept, note = cut([*BODY, "References", *entries, *tail, "A Proofs", *appendix_body(30)])
    assert kept[len(BODY) : len(BODY) + 2] == ["[bibliography removed]", "A Proofs"]
    assert "kept from 'A Proofs'" in note
