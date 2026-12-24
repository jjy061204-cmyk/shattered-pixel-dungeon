/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전'의 첫 층 (화면 25층): 요그제바가 떠난 텅 빈 보스방 (12-24, 사용자 기획)
 *  - 방은 원작 25층 그대로. 내려가는 계단은 봉인된 채 (요그제바를 쓰러뜨리기 전 모습), 그 앞에서 시작해 위쪽 계단으로 나감
 *  - 몹·물건·다시 나타나는 몹 없음. 이 층 몫의 물건·경험치는 다음 층(RegularLevel)에 얹음
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.watabou.noosa.audio.Music;

public class InvertedStartLevel extends HallsBossLevel {

	{
		//보스방은 원래 네 칸만 보이지만, 이 도전의 지옥은 어둡지 않음
		viewDistance = Dungeon.isChallenged( Challenges.DARKNESS ) ? 2 : 8;
	}

	@Override
	public void playLevelMusic() {
		Music.INSTANCE.playTracks( HallsLevel.HALLS_TRACK_LIST, HallsLevel.HALLS_TRACK_CHANCES, false );
	}

	@Override
	protected void flipStairs() {
		super.flipStairs();
		for (LevelTransition t : transitions){
			if (t.type != LevelTransition.Type.REGULAR_ENTRANCE) continue;
			//봉인된 문의 앞면 (가운데 세 칸). 영웅은 그 두 칸 앞에 섬
			t.top = t.bottom;
			t.centerCell += 2*width();
		}
	}

	@Override
	protected void createItems() {
		//비어 있음
	}

	//막힌 계단을 눌러 그 앞에 다가섰는지 (Hero.actTransition)
	public boolean atSealedStairs( int heroPos, int stairs ){
		LevelTransition t = getTransition( stairs );
		return t != null && t.type == LevelTransition.Type.REGULAR_ENTRANCE && adjacent( heroPos, stairs );
	}
}
