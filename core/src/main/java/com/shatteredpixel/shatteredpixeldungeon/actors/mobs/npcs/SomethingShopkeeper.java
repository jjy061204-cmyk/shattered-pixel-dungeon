/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전': 드워프 왕의 방 뒤뜰(화면 20층)에서 임프 대신 상점을 여는 수수께끼의 무언가 (12-24, 사용자 기획)
 *  - 생김새는 검은 혼돈 정령. 연기 같은 것이라 말이 통하지 않음 (사고파는 것은 됨)
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.SomethingSprite;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class SomethingShopkeeper extends Shopkeeper {

	{
		spriteClass = SomethingSprite.class;
	}

	private static final int TALKS = 5;

	private boolean seenBefore = false;
	private int lastTalk = -1;

	@Override
	protected boolean act() {
		if (!seenBefore && Dungeon.level.heroFOV[pos]) {
			seenBefore = true;
			yell( Messages.get( this, "greetings" ) );
		}
		return super.act();
	}

	//말을 걸 때마다 다른 연기 소리 (바로 앞과 같은 것은 피함)
	@Override
	public String chatText() {
		int i;
		do {
			i = Random.Int( TALKS );
		} while (i == lastTalk);
		lastTalk = i;
		return Messages.get( this, "talk_" + i );
	}

	@Override
	public void flee() {
		int cell = pos;
		super.flee();
		CellEmitter.get( cell ).burst( SmokeParticle.FACTORY, 10 );
	}

	private static final String SEEN = "seen";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( SEEN, seenBefore );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		seenBefore = bundle.getBoolean( SEEN );
	}
}
