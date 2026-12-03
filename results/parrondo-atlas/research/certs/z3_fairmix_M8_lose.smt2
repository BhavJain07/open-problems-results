; benchmark generated from python API
(set-info :status unknown)
(declare-fun p1 () Real)
(declare-fun p2 () Real)
(declare-fun g () Real)
(assert
 (> p1 0.0))
(assert
 (< p1 1.0))
(assert
 (> p2 0.0))
(assert
 (< p2 1.0))
(assert
 (> g 0.0))
(assert
 (< g 1.0))
(assert
 (let ((?x197 (* p1 (^ p2 7.0))))
 (= ?x197 (* (- 1.0 p1) (^ (- 1.0 p2) 7.0)))))
(assert
 (> p1 (/ 1.0 2.0)))
(assert
 (let ((?x448 (* (- 1.0 (+ (/ g 2.0) (* (- 1.0 g) p1))) (^ (- 1.0 (+ (/ g 2.0) (* (- 1.0 g) p2))) 7.0))))
(let ((?x9 (/ g 2.0)))
(let ((?x13 (+ ?x9 (* (- 1.0 g) p1))))
(let ((?x447 (- (* ?x13 (^ (+ ?x9 (* (- 1.0 g) p2)) 7.0)) ?x448)))
(>= ?x447 0.0))))))
(check-sat)
