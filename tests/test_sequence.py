import unittest

from geneweaver.sequence import (
    find_exact_match,
    gc_content_percentage,
    hamming_distance,
    normalize_dna_sequence,
    reverse_complement,
)


class TestNormalizeDNASequence(unittest.TestCase):
    def test_valid_uppercase_sequence(self):
        self.assertEqual(normalize_dna_sequence("ATGCGA"), "ATGCGA")

    def test_lowercase_sequence(self):
        self.assertEqual(normalize_dna_sequence("atgcga"), "ATGCGA")

    def test_sequence_with_whitespace(self):
        self.assertEqual(normalize_dna_sequence(" atg cga "), "ATGCGA")

    def test_empty_sequence(self):
        with self.assertRaises(ValueError):
            normalize_dna_sequence("")

    def test_whitespace_only_sequence(self):
        with self.assertRaises(ValueError):
            normalize_dna_sequence("   ")

    def test_invalid_dna_character(self):
        with self.assertRaises(ValueError):
            normalize_dna_sequence("ATGX")

    def test_non_string_input(self):
        with self.assertRaises(TypeError):
            normalize_dna_sequence(123)


class TestGCContentPercentage(unittest.TestCase):
    def test_calculates_gc_percentage(self):
        self.assertEqual(gc_content_percentage("ATGC"), 50.0)

    def test_normalizes_sequence_before_calculation(self):
        self.assertEqual(gc_content_percentage(" g c a "), 66.66666666666666)


class TestReverseComplement(unittest.TestCase):
    def test_reverse_complement(self):
        self.assertEqual(reverse_complement("ATGC"), "GCAT")

    def test_lowercase_sequence(self):
        self.assertEqual(reverse_complement("atgc"), "GCAT")

    def test_sequence_with_whitespace(self):
        self.assertEqual(reverse_complement("AT G C"), "GCAT")

    def test_invalid_sequence(self):
        with self.assertRaises(ValueError):
            reverse_complement("ATGX")


class TestFindExactMatch(unittest.TestCase):
    def test_returns_first_zero_based_position(self):
        self.assertEqual(find_exact_match("ACGTAC", "GTA"), 2)

    def test_returns_minus_one_when_absent(self):
        self.assertEqual(find_exact_match("ACGTAC", "GGG"), -1)

    def test_normalizes_case_and_whitespace(self):
        self.assertEqual(find_exact_match("ac gtac", " gT a "), 2)

    def test_match_at_start(self):
        self.assertEqual(find_exact_match("ACGTAC", "ACG"), 0)

    def test_match_at_end(self):
        self.assertEqual(find_exact_match("ACGTAC", "TAC"), 3)


class TestHammingDistance(unittest.TestCase):
    def test_identical_sequences_have_zero_distance(self):
        self.assertEqual(hamming_distance("ACGT", "ACGT"), 0)

    def test_counts_different_bases(self):
        self.assertEqual(hamming_distance("ACGT", "AGGA"), 2)

    def test_normalizes_case_and_whitespace(self):
        self.assertEqual(hamming_distance("ac gt", "AG GA"), 2)

    def test_rejects_different_lengths(self):
        with self.assertRaises(ValueError):
            hamming_distance("ACG", "ACGT")

    def test_rejects_invalid_dna(self):
        with self.assertRaises(ValueError):
            hamming_distance("ACGT", "ACGX")

    
def find_approximate_matches(
    sequence: str,
    pattern: str,
    max_mismatches: int
) -> list[tuple[int, int]]:
    """Find pattern occurrences within the allowed mismatch limit."""

    if isinstance(max_mismatches, bool) or not isinstance(max_mismatches, int):
        raise TypeError("Maximum mismatches must be an integer.")

    if max_mismatches < 0:
        raise ValueError("Maximum mismatches cannot be negative.")

    normalized_sequence = normalize_dna_sequence(sequence)
    normalized_pattern = normalize_dna_sequence(pattern)

    if len(normalized_pattern) > len(normalized_sequence):
        return []

    matches = []

    for start in range(
        len(normalized_sequence) - len(normalized_pattern) + 1
    ):
        window = normalized_sequence[start:start + len(normalized_pattern)]

        mismatches = sum(
            base_a != base_b
            for base_a, base_b in zip(window, normalized_pattern)
        )

        if mismatches <= max_mismatches:
            matches.append((start, mismatches))

    return matches


if __name__ == "__main__":
    unittest.main()


class TestFindApproximateMatches(unittest.TestCase):
    def test_finds_exact_match(self):
        self.assertEqual(
            find_approximate_matches("ATGCCGTA", "GCCG", 0),
            [(2, 0)],
        )

    def test_finds_match_with_one_mismatch(self):
        self.assertEqual(
            find_approximate_matches("ATGCCGTA", "GTCG", 1),
            [(2, 1)],
        )

    def test_finds_multiple_matches(self):
        self.assertEqual(
            find_approximate_matches("AAAAA", "AAA", 0),
            [(0, 0), (1, 0), (2, 0)],
        )

    def test_returns_empty_when_no_match(self):
        self.assertEqual(
            find_approximate_matches("AAAA", "CCCC", 1),
            [],
        )

    def test_pattern_longer_than_sequence(self):
        self.assertEqual(
            find_approximate_matches("AT", "ATGC", 1),
            [],
        )

    def test_rejects_negative_mismatch_limit(self):
        with self.assertRaises(ValueError):
            find_approximate_matches("ATGC", "ATGC", -1)

    def test_rejects_non_integer_mismatch_limit(self):
        with self.assertRaises(TypeError):
            find_approximate_matches("ATGC", "ATGC", 1.5)

