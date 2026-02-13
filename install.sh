#!/usr/bin/env bash
set -euo pipefail

# ============================================================================
# Perplexity API Simple - Installer
# ============================================================================
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/anombyte93/perplexity-api-simple/main/install.sh | bash
#   bash install.sh              # fresh install
#   bash install.sh --update     # pull latest & reinstall deps
#   bash install.sh --help       # show help
# ============================================================================

REPO="https://github.com/anombyte93/perplexity-api-simple.git"
INSTALL_DIR="${PERPLEXITY_INSTALL_DIR:-$HOME/perplexity-api-simple}"

# ---------------------------------------------------------------------------
# Colors (disabled when piped or in CI)
# ---------------------------------------------------------------------------
if [[ -t 1 ]] && [[ -z "${CI:-}" ]] && [[ -z "${NO_COLOR:-}" ]]; then
    GREEN='\033[0;32m'
    BLUE='\033[0;34m'
    YELLOW='\033[1;33m'
    RED='\033[0;31m'
    BOLD='\033[1m'
    NC='\033[0m'
else
    GREEN='' BLUE='' YELLOW='' RED='' BOLD='' NC=''
fi

info()    { printf "${BLUE}[info]${NC}  %s\n" "$*"; }
success() { printf "${GREEN}[ok]${NC}    %s\n" "$*"; }
warn()    { printf "${YELLOW}[warn]${NC}  %s\n" "$*"; }
err()     { printf "${RED}[error]${NC} %s\n" "$*" >&2; }
die()     { err "$@"; exit 1; }

# ---------------------------------------------------------------------------
# Dependency checks
# ---------------------------------------------------------------------------
command -v python3 >/dev/null 2>&1 || die "python3 is required but not found. Install Python 3.8+ first."
command -v git     >/dev/null 2>&1 || die "git is required but not found."
command -v pip     >/dev/null 2>&1 || command -v pip3 >/dev/null 2>&1 || {
    warn "pip not found on PATH — will use python3 -m pip"
}

# ---------------------------------------------------------------------------
# Update mode (existing installation)
# ---------------------------------------------------------------------------
do_update() {
    if [[ ! -d "$INSTALL_DIR" ]]; then
        die "No installation found at $INSTALL_DIR. Run without --update for a fresh install."
    fi

    info "Updating existing installation at ${BOLD}$INSTALL_DIR${NC}..."
    cd "$INSTALL_DIR"

    git pull --ff-only || {
        warn "Fast-forward pull failed — trying merge pull"
        git pull || die "Git pull failed. Resolve conflicts manually."
    }

    if [[ -d "$INSTALL_DIR/venv" ]]; then
        source "$INSTALL_DIR/venv/bin/activate"
    else
        warn "venv not found — creating new virtual environment"
        python3 -m venv "$INSTALL_DIR/venv"
        source "$INSTALL_DIR/venv/bin/activate"
    fi

    pip install -q --upgrade pip 2>/dev/null || true
    pip install -q -r requirements.txt

    success "Updated to latest version"
    print_next_steps
}

# ---------------------------------------------------------------------------
# Fresh install
# ---------------------------------------------------------------------------
do_install() {
    if [[ -d "$INSTALL_DIR" ]]; then
        info "Existing installation found at $INSTALL_DIR"
        info "Switching to update mode..."
        do_update
        return
    fi

    info "Installing Perplexity API Simple to ${BOLD}$INSTALL_DIR${NC}..."
    echo ""

    # Clone
    info "Cloning repository..."
    git clone --depth 1 "$REPO" "$INSTALL_DIR" || die "Failed to clone repository."
    success "Cloned repository"

    cd "$INSTALL_DIR"

    # Create venv
    info "Creating Python virtual environment..."
    python3 -m venv "$INSTALL_DIR/venv" || die "Failed to create virtual environment."
    source "$INSTALL_DIR/venv/bin/activate"
    success "Created venv"

    # Install dependencies
    info "Installing dependencies..."
    pip install -q --upgrade pip 2>/dev/null || true
    pip install -q -r requirements.txt || die "Failed to install dependencies."
    success "Installed dependencies"

    # Create .env from template if needed
    if [[ ! -f "$INSTALL_DIR/.env" ]] && [[ -f "$INSTALL_DIR/.env.example" ]]; then
        cp "$INSTALL_DIR/.env.example" "$INSTALL_DIR/.env"
        warn "Created .env from template — edit it with your Perplexity cookie"
    elif [[ ! -f "$INSTALL_DIR/.env" ]]; then
        printf 'PERPLEXITY_COOKIE=\n' > "$INSTALL_DIR/.env"
        warn "Created empty .env — add your Perplexity cookie or use the Chrome extension"
    fi

    echo ""
    success "Installation complete!"
    print_next_steps
}

# ---------------------------------------------------------------------------
# Next steps
# ---------------------------------------------------------------------------
print_next_steps() {
    echo ""
    printf "${GREEN}${BOLD}Next steps:${NC}\n"
    echo "  1. cd $INSTALL_DIR"
    echo "  2. Edit .env with your Perplexity cookie (or use the Chrome extension)"
    echo "  3. source venv/bin/activate && python src/perplexity_api_server.py"
    echo "  4. Open http://localhost:8765 to generate API keys"
    echo ""
    echo "  Or use Docker:"
    echo "    cp .env.example .env && docker-compose up -d"
    echo ""
    printf "  Override install location: ${YELLOW}PERPLEXITY_INSTALL_DIR=/my/path${NC} bash install.sh\n"
    echo "  Docs: https://github.com/anombyte93/perplexity-api-simple"
    echo ""
}

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
show_help() {
    printf "Perplexity API Simple — Installer\n\n"
    printf "Usage:\n"
    printf "  bash install.sh              Fresh install (or update if already installed)\n"
    printf "  bash install.sh --update     Pull latest changes and reinstall deps\n"
    printf "  bash install.sh --help       Show this help\n"
    printf "\n"
    printf "Environment variables:\n"
    printf "  PERPLEXITY_INSTALL_DIR       Override install location (default: ~/perplexity-api-simple)\n"
    printf "\n"
    printf "One-liner install:\n"
    printf "  curl -fsSL https://raw.githubusercontent.com/anombyte93/perplexity-api-simple/main/install.sh | bash\n"
    printf "\n"
}

# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
main() {
    case "${1:-}" in
        --update|-u)
            do_update
            ;;
        --help|-h)
            show_help
            ;;
        "")
            do_install
            ;;
        *)
            die "Unknown argument: $1 (try --help)"
            ;;
    esac
}

main "$@"
