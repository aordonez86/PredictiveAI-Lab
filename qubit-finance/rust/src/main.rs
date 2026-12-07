use std::{env, error::Error, fs, io::{self, Write}};

fn validate(data: &str) -> Result<(), String> {
    let mut tokens = data.split_whitespace();
    let n: usize = tokens.next().ok_or("Missing size")?.parse().map_err(|_| "Invalid size")?;
    let k: usize = tokens.next().ok_or("Missing cardinality")?.parse().map_err(|_| "Invalid cardinality")?;
    if !(2..=16).contains(&n) || k == 0 || k >= n { return Err("Invalid dimensions".into()); }
    let values: Vec<f64> = tokens.map(str::parse).collect::<Result<_,_>>().map_err(|_| "Invalid number")?;
    if values.len() != n+n*n || values.iter().any(|v| !v.is_finite()) { return Err("Invalid numeric matrix".into()); }
    for i in 0..n {
        for j in 0..n {
            if (values[n+i*n+j]-values[n+j*n+i]).abs()>1e-12 { return Err("Asymmetric covariance".into()); }
        }
    }
    Ok(())
}
fn main() -> Result<(),Box<dyn Error>> {
    let args: Vec<_> = env::args().collect();
    if args.len()!=2 {return Err("usage: qubit-ingest instance.txt".into());}
    let data=fs::read_to_string(&args[1])?;
    validate(&data).map_err(io::Error::other)?;
    io::stdout().lock().write_all(data.as_bytes())?;
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn valid() {assert!(validate("2 1 .1 .2 .04 .01 .01 .03").is_ok());}
    #[test] fn asymmetry() {assert!(validate("2 1 .1 .2 .04 .02 .01 .03").is_err());}
    #[test] fn missing() {assert!(validate("2 1 .1").is_err());}
    #[test] fn bad_number() {assert!(validate("2 1 NaN .2 .04 .01 .01 .03").is_err());}
}
