package main

import (
	"fmt"
	"runtime"
)

// Mot est remplacé par le setup, puis par les contrôles quand ils reconstruisent.
const Mot = "MOT_A_REMPLACER"

func main() {
	fmt.Printf("GOARCH=%s mot=%s\n", runtime.GOARCH, Mot)
}
