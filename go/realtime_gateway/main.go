package main

import (
	"encoding/json"
	"log"
	"math"
	"math/rand"
	"net/http"
	"sort"
	"strconv"
	"time"
)

type Profile struct {
	UserID      int64     `json:"user_id"`
	UpdatedAt   time.Time `json:"updated_at"`
	InterestVec []float64 `json:"interest_vec"`
}

type Candidate struct {
	CreatorID int64   `json:"creator_id"`
	Score     float64 `json:"score"`
}

type RecommendationResponse struct {
	UserID      int64       `json:"user_id"`
	Candidates  []Candidate `json:"candidates"`
	LatencyMS   int64       `json:"latency_ms"`
	GeneratedAt time.Time   `json:"generated_at"`
}

var globalizedProfiles = map[int64]Profile{}

func seedProfiles() {
	rng := rand.New(rand.NewSource(42))
	for userID := int64(1); userID <= 2000; userID++ {
		vec := make([]float64, 16)
		for i := range vec {
			vec[i] = rng.Float64()
		}
		globalizedProfiles[userID] = Profile{
			UserID:      userID,
			UpdatedAt:   time.Now().Add(-time.Duration(rng.Intn(600)) * time.Second),
			InterestVec: vec,
		}
	}
}

func dot(a, b []float64) float64 {
	if len(a) != len(b) {
		return 0
	}
	var sum float64
	for i := range a {
		sum += a[i] * b[i]
	}
	return sum
}

func norm(a []float64) float64 {
	return math.Sqrt(dot(a, a))
}

func cosineSimilarity(a, b []float64) float64 {
	den := norm(a) * norm(b)
	if den == 0 {
		return 0
	}
	return dot(a, b) / den
}

func recommend(userID int64, n int) ([]Candidate, bool) {
	profile, ok := globalizedProfiles[userID]
	if !ok {
		return nil, false
	}

	candidates := make([]Candidate, 0, len(globalizedProfiles)-1)
	for creatorID, creatorProfile := range globalizedProfiles {
		if creatorID == userID {
			continue
		}
		score := cosineSimilarity(profile.InterestVec, creatorProfile.InterestVec)
		// Fresh profiles receive slight boost to mimic online training feedback loops.
		recencyBoost := 1.0 - math.Min(time.Since(creatorProfile.UpdatedAt).Seconds()/1200.0, 0.25)
		candidates = append(candidates, Candidate{
			CreatorID: creatorID,
			Score:     score * recencyBoost,
		})
	}

	sort.Slice(candidates, func(i, j int) bool {
		return candidates[i].Score > candidates[j].Score
	})

	if n > len(candidates) {
		n = len(candidates)
	}
	return candidates[:n], true
}

func healthz(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(map[string]any{
		"status":   "ok",
		"profiles": len(globalizedProfiles),
		"service":  "realtime-gateway",
	})
}

func recommendHandler(w http.ResponseWriter, r *http.Request) {
	start := time.Now()
	userIDRaw := r.URL.Query().Get("user_id")
	if userIDRaw == "" {
		http.Error(w, "missing user_id query param", http.StatusBadRequest)
		return
	}

	userID, err := strconv.ParseInt(userIDRaw, 10, 64)
	if err != nil {
		http.Error(w, "invalid user_id", http.StatusBadRequest)
		return
	}

	topN := 10
	if val := r.URL.Query().Get("top_n"); val != "" {
		if parsed, parseErr := strconv.Atoi(val); parseErr == nil && parsed > 0 {
			topN = parsed
		}
	}

	candidates, ok := recommend(userID, topN)
	if !ok {
		http.Error(w, "user profile not found", http.StatusNotFound)
		return
	}

	resp := RecommendationResponse{
		UserID:      userID,
		Candidates:  candidates,
		LatencyMS:   time.Since(start).Milliseconds(),
		GeneratedAt: time.Now(),
	}

	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

func main() {
	seedProfiles()

	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", healthz)
	mux.HandleFunc("/recommend", recommendHandler)

	server := &http.Server{
		Addr:         ":8080",
		Handler:      mux,
		ReadTimeout:  2 * time.Second,
		WriteTimeout: 2 * time.Second,
	}

	log.Println("realtime gateway listening on :8080")
	log.Fatal(server.ListenAndServe())
}
