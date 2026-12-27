package main

import (
	"bytes"
	"fmt"
	"io/ioutil"
	"log"
	"math"
	"net/http"
	"os"
	"strconv"
	"strings"

	"github.com/sidleal/simpligo-cloze/web/tools/senter"
)

const simpligoRankingURI = "http://simpligo-ranking:8080/api/v1/ranking/ranking3f"

type SimpligoRankingResultItem struct {
	Index    int    `json:"i"`
	Sentence string `json:"s"`
	Value    int    `json:"v"`
	Color    string `json:"c"`
}

func simpligoRankingHandler(w http.ResponseWriter, r *http.Request) {

	pInfo := pageInfo
	pInfo.ShowResults = false

	text := r.FormValue("text")

	if text != "" {

		nWords := strings.Count(text, " ") + 1
		if nWords > 1000 {
			ret := "Text is too big. / Texto muito longo."
			log.Println(ret)
			pInfo.Message = ret
			pInfo.ShowMessage = true

		} else {

			jsonFeatsList := "["
			sentList := []string{}
			parsed := senter.ParseText(text)
			for _, p := range parsed.Paragraphs {
				for _, s := range p.Sentences {
					_, list, err := callMetrix("_all", s.Text)
					if err != nil {
						log.Println(err)
						w.WriteHeader(http.StatusInternalServerError)
						fmt.Fprint(w, "Error "+err.Error())
						return
					}
					jsonFeatsList += metrixResultToJSON(list) + ","
					sentList = append(sentList, s.Text)
				}
			}
			jsonFeatsList = strings.Trim(jsonFeatsList, ",") + "]"

			list, err := callSimpligoRanking(jsonFeatsList, len(sentList))
			if err != nil {
				http.Error(w, "Ranking unavailable / Avaliação indisponível.", http.StatusBadGateway)
				return
			}
			for i, v := range list {
				it := SimpligoRankingResultItem{}
				it.Index = i + 1
				it.Sentence = sentList[i]
				it.Value = int(v * 100)

				if it.Value < 26 {
					it.Color = "green"
				} else if it.Value < 51 {
					it.Color = "orange"
				} else if it.Value < 76 {
					it.Color = "darkorange"
				} else {
					it.Color = "red"
				}

				pInfo.SimpligoRankingList = append(pInfo.SimpligoRankingList, it)
			}

			pInfo.ShowResults = true
			pInfo.Text = text
		}
	}

	templateHandler(w, r, "ranking", pInfo)
}

func callSimpligoRanking(featList string, n int) ([]float64, error) {
	uri := strings.TrimSpace(os.Getenv("SIMPLIGO_RANKING_URI"))
	if uri == "" {
		uri = simpligoRankingURI
	}
	resp, err := http.Post(uri, "text", bytes.NewReader([]byte(featList)))
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return nil, fmt.Errorf("ranking returned HTTP %d", resp.StatusCode)
	}
	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	fields := strings.Split(string(body), ",")
	if len(fields) != n {
		return nil, fmt.Errorf("expected %d scores, got %d", n, len(fields))
	}
	scores := make([]float64, n)
	for i, field := range fields {
		v, err := strconv.ParseFloat(strings.TrimSpace(field), 64)
		if err != nil || math.IsNaN(v) || math.IsInf(v, 0) {
			return nil, fmt.Errorf("invalid score at position %d", i+1)
		}
		scores[i] = v
	}
	return scores, nil
}
