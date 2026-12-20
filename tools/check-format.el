;;; check-format.el --- Formatting check for latex-structure -*- lexical-binding: t; -*-

;; Copyright (C) 2026 Blaine Mooers

;; This file is not part of GNU Emacs.

;;; Commentary:

;; Used by `make lint-format'.  Emacs Lisp has no separate formatter;
;; the standard layout is the one that `indent-region' produces.  This
;; file checks that each source file is already indented that way, has
;; no tab characters, and has no trailing whitespace.  Run it after the
;; package and the tests are loaded, so that the indentation rules of
;; the package's own macros are known.
;;
;; `lst-format-fix' rewrites the files instead of checking them.

;;; Code:

(defun lst-format--problems (file fix)
  "Return a list of formatting problems in FILE.
When FIX is non-nil, repair the problems and save FILE instead."
  (let (problems)
    (with-temp-buffer
      (insert-file-contents file)
      (emacs-lisp-mode)
      (setq indent-tabs-mode nil)
      (let ((original (buffer-string))
            (inhibit-message t))
        (goto-char (point-min))
        (when (search-forward "\t" nil t)
          (push "contains tab characters" problems)
          (untabify (point-min) (point-max)))
        (goto-char (point-min))
        (when (re-search-forward "[ \t]+$" nil t)
          (push (format "trailing whitespace at line %d"
                        (line-number-at-pos))
                problems)
          (delete-trailing-whitespace))
        (let ((before-indent (buffer-string)))
          (indent-region (point-min) (point-max))
          (unless (equal before-indent (buffer-string))
            (push "indentation differs from `indent-region'" problems)))
        (when (and fix (not (equal original (buffer-string))))
          (write-region nil nil file))))
    (nreverse problems)))

(defun lst-format--run (fix)
  "Check the files named on the command line; repair them when FIX is non-nil.
Exit with status 1 when a file has problems and FIX is nil."
  (let ((failed nil))
    (dolist (file command-line-args-left)
      (let ((problems (lst-format--problems file fix)))
        (if (null problems)
            (message "%s: formatted" file)
          (setq failed t)
          (dolist (problem problems)
            (message "%s: %s%s" file problem (if fix " (fixed)" ""))))))
    (setq command-line-args-left nil)
    (when (and failed (not fix))
      (kill-emacs 1))))

(defun lst-format-check ()
  "Check the formatting of the files named on the command line."
  (lst-format--run nil))

(defun lst-format-fix ()
  "Repair the formatting of the files named on the command line."
  (lst-format--run t))

(provide 'check-format)
;;; check-format.el ends here
