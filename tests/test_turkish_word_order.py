import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/turkish-word-order-fa/scripts"))
import turkish_word_order as t  # noqa: E402

SCRIPT = ROOT / "skills/turkish-word-order-fa/scripts/turkish_word_order.py"


def rules(sentence):
    return [i.rule for i in t.check(sentence)]


# --- pair bank: every wrong sentence flags its rule, every correct is
# clean, and fix() turns wrong into correct exactly -----------------------
def test_pair_bank():
    pairs = t.load_pairs()
    assert len(pairs) >= 30
    for pair in pairs:
        assert rules(pair["wrong"])[0] == pair["rule"], pair
        assert t.check(pair["correct"]) == [], pair
        assert t.fix(pair["wrong"]) == pair["correct"], pair


def test_all_rules_covered_by_pairs():
    covered = {p["rule"] for p in t.load_pairs()}
    assert covered == set(t.RULES)


# --- individual rules ------------------------------------------------------
def test_verb_final():
    assert rules("Ben gidiyorum okula.") == ["TWO-01"]
    assert t.fix("Ben gidiyorum okula.") == "Ben okula gidiyorum."


def test_adjective_before_noun():
    assert rules("Ben kitap güzel okudum.") == ["TWO-02"]


def test_plural_after_number():
    assert rules("İki kitaplar aldım.") == ["TWO-03"]
    assert rules("3 evler gördüm.") == ["TWO-03"]


def test_question_particle_attached():
    assert rules("Geliyormusun?") == ["TWO-04"]
    assert t.fix("Geliyormusun?") == "Geliyor musun?"


def test_question_particle_harmony():
    assert rules("Geliyor misin?") == ["TWO-04"]
    assert rules("Geldi musun?") == ["TWO-04"]


def test_degil_placement():
    assert rules("Ev değil güzel.") == ["TWO-05"]
    assert t.fix("O gidiyor değil.") == "O gitmiyor."


def test_var_yok_final():
    assert rules("Evde var kitap.") == ["TWO-06"]
    assert rules("Masada yok defter.") == ["TWO-06"]


def test_postposition_after_noun():
    assert rules("İle arkadaş okula gittim.") == ["TWO-07"]


def test_question_word_preverbal():
    assert rules("Ne sen yapıyorsun?") == ["TWO-08"]
    assert rules("Sen yapıyorsun ne?") == ["TWO-08"]


def test_bir_before_noun():
    assert rules("Kitap bir aldım.") == ["TWO-09"]


def test_cok_daha_en_before_adjective():
    assert rules("Ev güzel çok.") == ["TWO-10"]
    assert rules("Bu kitap pahalı daha.") == ["TWO-10"]


def test_hic_negative():
    assert rules("Ben hiç gidiyorum.") == ["TWO-11"]


def test_adjective_no_plural():
    assert rules("Büyükler evler gördüm.") == ["TWO-12"]


# --- conservative guards: correct Turkish must stay clean ------------------
def test_predicate_adjective_is_clean():
    assert t.check("Ev büyük.") == []
    assert t.check("Kitap benim.") == []


def test_subject_question_is_clean():
    assert t.check("Kim kitabı okudu?") == []
    assert t.check("Hangi kitabı okudun?") == []
    assert t.check("Kaç kitap aldın?") == []
    assert t.check("Ne zaman geldin?") == []


def test_adverbial_sonra_is_clean():
    assert t.check("Sonra eve gittim.") == []


def test_var_mi_is_clean():
    assert t.check("Evde kitap var mı?") == []
    assert t.check("Öğrenci değil misin?") == []


def test_compound_sentence_is_clean():
    assert t.check("Ben okula gidiyorum ve kitap okuyorum.") == []


def test_unknown_words_never_flagged():
    assert t.check("Zebra quantum flamingo.") == []


def test_verb_form_generation():
    assert "gidiyorum" in t.VERB_FORMS
    assert "gitmiyorum" in t.VERB_FORMS
    assert "gideceğim" in t.VERB_FORMS
    assert "okuyorum" in t.VERB_FORMS
    assert "yiyorum" in t.VERB_FORMS
    assert "yiyeceğim" in t.VERB_FORMS
    assert "konuştum" in t.VERB_FORMS


# --- CLI -------------------------------------------------------------------
def run_cli(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
                          capture_output=True, text=True)


def test_cli_check_exit_codes():
    assert run_cli("check", "Ben okula gidiyorum.").returncode == 0
    bad = run_cli("check", "Ben gidiyorum okula.")
    assert bad.returncode == 1
    assert "TWO-01" in bad.stdout


def test_cli_fix_and_rules():
    assert run_cli("fix", "İki kitaplar aldım.").stdout.strip() == \
        "İki kitap aldım."
    out = run_cli("rules").stdout
    assert "TWO-01" in out and "TWO-12" in out


def test_cli_quiz_and_anki(tmp_path):
    quiz = run_cli("quiz", "--seed", "7", "--reveal")
    assert quiz.returncode == 0 and "Answer:" in quiz.stdout
    target = tmp_path / "cards.tsv"
    assert run_cli("anki", str(target)).returncode == 0
    lines = target.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == len(t.load_pairs())
    assert all("\t" in line for line in lines)
