use std::{env, fs, io::{self, Write}, error::Error};

fn validate(input: &str) -> Result<String, String> {
    let values: Vec<usize> = input.split_whitespace().map(str::parse)
        .collect::<Result<_, _>>().map_err(|_| "non-integer input")?;
    if values.len() < 2 { return Err("missing size".into()); }
    let (jobs, machines) = (values[0], values[1]);
    if !(1..=100).contains(&jobs) || !(1..=100).contains(&machines)
        || jobs * machines > 1000 || values.len() != 2 + 2 * jobs * machines {
        return Err("invalid instance dimensions".into());
    }
    for job in values[2..].chunks_exact(2 * machines) {
        let mut seen = vec![false; machines];
        for operation in job.chunks_exact(2) {
            let (machine, duration) = (operation[0], operation[1]);
            if machine >= machines || seen[machine] || !(1..=100000).contains(&duration) {
                return Err("invalid operation".into());
            }
            seen[machine] = true;
        }
    }
    Ok(input.to_string())
}
fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args().collect();
    if args.len() != 2 { return Err("usage: chronos-ingest instance".into()); }
    let data = fs::read_to_string(&args[1])?;
    let valid = validate(&data).map_err(io::Error::other)?;
    io::stdout().lock().write_all(valid.as_bytes())?;
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn good() { assert!(validate("1 2 0 4 1 2").is_ok()); }
    #[test] fn repeated() { assert!(validate("1 2 0 4 0 2").is_err()); }
    #[test] fn bad_duration() { assert!(validate("1 1 0 0").is_err()); }
    #[test] fn wrong_count() { assert!(validate("2 1 0 4").is_err()); }
}
