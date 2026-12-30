<?php
// Receives the enquiry form: emails it and keeps a CSV copy outside the web root.
$to = '__EMAIL__';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: index.html'); exit; }
function f($k) { $v = $_POST[$k] ?? ''; return is_string($v) ? trim(preg_replace('/[\r\n\t]+/', ' ', substr($v, 0, 300))) : ''; }
if (f('website') !== '') { header('Location: thank-you.html'); exit; } // spam trap: no conversion
$name = f('name'); $phone = f('phone');
if ($name === '' || !preg_match('/^\+?[0-9 ()-]{10,18}$/', $phone) || f('consent') === '') {
  http_response_code(422);
  exit('Please go back and enter your name, a valid phone number and tick the consent box.');
}
$keys = ['name','phone','email','park','date','people','page','gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
$row = [date('c')]; $body = '';
foreach ($keys as $k) {
  $v = f($k);
  $body .= "$k: $v\n";
  $row[] = preg_match('/^[=+\-@]/', $v) ? "'$v" : $v; // stop spreadsheet formula injection
}
$saved = false;
$fh = @fopen(dirname($_SERVER['DOCUMENT_ROOT']) . '/jungle-leads.csv', 'a');
if ($fh) { flock($fh, LOCK_EX); $saved = fputcsv($fh, $row, ',', '"', '') !== false; fclose($fh); }
$host = preg_replace('/^www\./', '', parse_url('__DOMAIN__', PHP_URL_HOST));
$sent = mail($to, 'New safari enquiry: ' . f('park'), $body, "From: website@$host\r\nContent-Type: text/plain; charset=UTF-8");
if (!$saved && !$sent) { http_response_code(500); exit('Sorry, we could not receive your enquiry. Please call or WhatsApp us.'); }
header('Location: thank-you.html?ok=1');
