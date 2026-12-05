use std::{collections::HashSet, env, error::Error, fs, io::{self, Write}};

fn ingest(input: &str) -> Result<String, String> {
    let mut lines = input.lines();
    if lines.next() != Some("id\ttitle\ttext") {
        return Err("invalid corpus header".into());
    }
    let mut ids = HashSet::new();
    let mut bodies = HashSet::new();
    let mut output = String::from("id\ttitle\ttext\n");
    for (i, line) in lines.enumerate() {
        let fields: Vec<_> = line.split('\t').collect();
        if fields.len() != 3 || fields.iter().any(|s| s.trim().is_empty() || s.chars().any(char::is_control)) {
            return Err(format!("invalid record at line {}", i + 2));
        }
        if !fields[0].bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_') {
            return Err(format!("invalid id at line {}", i + 2));
        }
        if !ids.insert(fields[0]) || !bodies.insert(fields[2].trim().to_lowercase()) {
            return Err(format!("duplicate record at line {}", i + 2));
        }
        output.push_str(line);
        output.push('\n');
    }
    if ids.is_empty() { return Err("empty corpus".into()); }
    Ok(output)
}

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args().collect();
    if args.len() != 2 { return Err("usage: vector-ingest corpus.tsv".into()); }
    let input = fs::read_to_string(&args[1])?;
    let output = ingest(&input).map_err(io::Error::other)?;
    io::stdout().lock().write_all(output.as_bytes())?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn valid() { let s = "id\ttitle\ttext\nC1\tTítulo\tTexto\n"; assert_eq!(ingest(s).unwrap(), s); }
    #[test]
    fn duplicates() { assert!(ingest("id\ttitle\ttext\nC1\tx\ty\nC1\tz\tw\n").is_err()); }
    #[test]
    fn malformed() { assert!(ingest("id\ttitle\ttext\nC1\tx\n").is_err()); }
    #[test]
    fn empty() { assert!(ingest("id\ttitle\ttext\n").is_err()); }
}
