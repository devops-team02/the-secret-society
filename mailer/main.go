package main

import (
	"fmt"
	"log"
	"net/http"
)

func health(w http.ResponseWriter, r *http.Request) {
	if _, err := fmt.Fprint(w, "ok"); err != nil {
		log.Printf("writing health response: %v", err)
	}
}

func main() {
	http.HandleFunc("/health", health)

	log.Println("mailer is listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
