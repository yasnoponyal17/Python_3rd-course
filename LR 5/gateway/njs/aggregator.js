async function matchCenter(r) {
    var parts = r.uri.split('/');
    var matchId = parts[parts.length - 1];

    var results = await Promise.all([
        r.subrequest('/_internal/matches/' + matchId),
        r.subrequest('/_internal/stats/' + matchId)
    ]);

    var matchRes = results[0];
    var statsRes = results[1];

    r.headersOut['Content-Type'] = 'application/json; charset=utf-8';

    if (matchRes.status === 404) {
        r.return(404, JSON.stringify({
            error: 'Not Found',
            detail: 'Матч #' + matchId + ' не найден'
        }));
        return;
    }

    if (matchRes.status !== 200) {
        r.return(502, JSON.stringify({
            error: 'Bad Gateway',
            detail: 'Сервис матчей ответил с кодом ' + matchRes.status
        }));
        return;
    }

    var match = JSON.parse(matchRes.responseText);
    var stats = null;
    var warnings = [];

    if (statsRes.status === 200) {
        try {
            stats = JSON.parse(statsRes.responseText);
        } catch (e) {
            warnings.push('Некорректный ответ от stats-service');
        }
    } else {
        warnings.push('stats-service не ответил вовремя (HTTP ' + statsRes.status + ')');
    }

    var result = {
        aggregated_by: 'nginx-njs',
        requested_by: r.variables.auth_user || 'anonymous',
        request_id: r.variables.req_id,
        partial: warnings.length > 0,
        warnings: warnings,
        match: match,
        stats: stats
    };

    r.return(200, JSON.stringify(result));
}

export default { matchCenter };