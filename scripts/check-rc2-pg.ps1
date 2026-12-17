$ErrorActionPreference='Stop'
$db="rc2check_"+[guid]::NewGuid().ToString("N").Substring(0,10)
$copy=$db+"_restore"
function Invoke-PgCheck { docker exec janseva-postgres @args; if ($LASTEXITCODE) {throw "postgres check failed"} }
function Read-Snapshot { Invoke-PgCheck psql -U janseva -d janseva_ai -Atc "select (select version_num from alembic_version), (select count(*) from users),(select count(*) from workspace_documents),(select count(*) from dashboard_profiles)" }
$before=Read-Snapshot
Invoke-PgCheck createdb -U janseva $db
Invoke-PgCheck createdb -U janseva $copy
foreach($rev in 'c7a6e5d4f3b2','f3b1c8d2e904'){
  $code="import os,subprocess;os.environ['DATABASE_URL']=os.environ['DATABASE_URL'].rsplit('/',1)[0]+'/$db';subprocess.run(['alembic','upgrade','$rev'],check=True)"
  docker exec janseva-backend python -c $code
  if ($LASTEXITCODE) {throw 'upgrade failed'}
  if ((Invoke-PgCheck psql -U janseva -d $db -Atc 'TABLE alembic_version') -ne $rev){throw 'revision mismatch'}
  if ($rev -like 'c7*'){Invoke-PgCheck psql -U janseva -d $db -c 'create table persistence_probe(id int primary key); insert into persistence_probe values(726)'}
}
Invoke-PgCheck pg_dump -U janseva -Fc -f "/tmp/$db.dump" $db
Invoke-PgCheck pg_restore -U janseva -e -d $copy "/tmp/$db.dump"
docker restart janseva-postgres
if ($LASTEXITCODE){throw 'restart failed'}
for ($i=0; $i -lt 30; $i++){
 docker exec janseva-postgres pg_isready -h 127.0.0.1 -U janseva -d janseva_ai
 if (!$LASTEXITCODE){break}
 Start-Sleep 1
}
Invoke-PgCheck unlink "/tmp/$db.dump"
if ((Read-Snapshot) -ne $before){throw 'live snapshot mismatch'}
foreach($name in $db,$copy){
 if ((Invoke-PgCheck psql -U janseva -d $name -Atc 'select id from persistence_probe') -ne '726'){throw 'probe missing'}
 Invoke-PgCheck dropdb -U janseva $name
}
'PASS upgrade restore persistence and live counts'
docker port janseva-postgres
