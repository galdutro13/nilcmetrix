package main

import (
	"errors"
	"io"
	"io/ioutil"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestPreProcCrase(t *testing.T) {
	for _, s := range []string{"Vou às aulas", "Vou as aulas", "àquela rua", "Àquela rua", "volte à", "à", "ir à casa", "às", "aí,àquele"} {
		if got := preProc(s); got != s {
			t.Errorf("preProc(%q) = %q", s, got)
		}
	}
}

type rankingTransport func(*http.Request) (*http.Response, error)

func (f rankingTransport) RoundTrip(r *http.Request) (*http.Response, error) {
	return f(r)
}

func rankingEnv(t *testing.T, key, value string) {
	t.Helper()
	old, exists := os.LookupEnv(key)
	t.Cleanup(func() {
		if exists {
			os.Setenv(key, old)
		} else {
			os.Unsetenv(key)
		}
	})
	if value == "" {
		os.Unsetenv(key)
	} else {
		os.Setenv(key, value)
	}
}

// Exercise the handler and HTML without network requests or external models.
func rankingPage(t *testing.T, text, uri string, status int, payload string) (*httptest.ResponseRecorder, string) {
	t.Helper()
	bin := t.TempDir()
	if err := ioutil.WriteFile(filepath.Join(bin, "python3"), []byte("#!/bin/sh\necho '++ words:2, ++'\n"), 0700); err != nil {
		t.Fatal(err)
	}
	rankingEnv(t, "PATH", bin+":"+os.Getenv("PATH"))
	rankingEnv(t, "SIMPLIGO_RANKING_URI", uri)
	if uri == "empty" {
		os.Setenv("SIMPLIGO_RANKING_URI", "")
	}
	old := http.DefaultTransport
	defer func() { http.DefaultTransport = old }()
	dest := ""
	http.DefaultTransport = rankingTransport(func(r *http.Request) (*http.Response, error) {
		dest = r.URL.String()
		defer r.Body.Close()
		b, err := ioutil.ReadAll(r.Body)
		if err != nil || strings.Count(string(b), "\"words\":2") != strings.Count(text, ".") {
			t.Fatalf("unexpected features %q, %v", b, err)
		}
		if status == 0 {
			return nil, errors.New("offline")
		}
		return &http.Response{StatusCode: status, Header: make(http.Header), Body: io.NopCloser(strings.NewReader(payload))}, nil
	})
	w := httptest.NewRecorder()
	r := httptest.NewRequest(http.MethodGet, "/ranking?text="+url.QueryEscape(text), nil)
	simpligoRankingHandler(w, r)
	return w, dest
}

func TestRankingAddress(t *testing.T) {
	const base = "http://simpligo-ranking:8080/api/v1/ranking/ranking3f"
	for _, tc := range []struct{ setting, want string }{
		{"", base}, {"empty", base}, {"  ", base}, {" http://example.invalid/rank  ", "http://example.invalid/rank"}, {"", base},
	} {
		w, got := rankingPage(t, "Ana chegou.", tc.setting, 200, "0.5")
		if got != tc.want || w.Code != 200 {
			t.Errorf("setting %q sent to %q, want %q, status %d", tc.setting, got, tc.want, w.Code)
		}
	}
}

func TestRankingScores(t *testing.T) {
	for _, tc := range []struct {
		name              string
		status            int
		data, text, score string
	}{
		{"zero", 200, "0", "Ana chegou.", "<td>0</td>"},
		{"pair", 200, "0.25, 0.51\n", "Ana chegou. Pedro saiu.", "<td>51</td>"},
		{"unavailable", 503, "0", "Ana chegou.", ""},
		{"empty", 200, "", "Ana chegou.", ""},
		{"short", 200, "0.5", "Ana chegou. Pedro saiu.", ""},
		{"excess", 200, "0.5,0", "Ana chegou.", ""},
		{"partial", 200, "0.5,erro", "Ana chegou. Pedro saiu.", ""},
		{"nonnumeric", 200, "falhou", "Ana chegou.", ""},
		{"nan", 200, "NaN", "Ana chegou.", ""},
		{"infinite", 200, "+Inf", "Ana chegou.", ""},
		{"offline", 0, "", "Ana chegou.", ""},
	} {
		t.Run(tc.name, func(t *testing.T) {
			w, _ := rankingPage(t, tc.text, "http://example.invalid/rank", tc.status, tc.data)
			page := w.Body.String()
			results := strings.Contains(page, "id=\"table_results\"")
			if tc.score == "" {
				if w.Code != http.StatusBadGateway || results || strings.Contains(page, "<td>0</td>") {
					t.Errorf("expected failure without scores, got %d, table=%v", w.Code, results)
				}
			} else if w.Code != 200 || !results || !strings.Contains(page, tc.score) || (tc.name == "pair" && !strings.Contains(page, "<td>25</td>")) {
				t.Errorf("missing valid result %s, status %d, table=%v", tc.score, w.Code, results)
			}
		})
	}
}
