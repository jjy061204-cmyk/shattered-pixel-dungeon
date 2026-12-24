/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 값을 끌어서 정하는 막대: [-] 막대·손잡이 [+], 위에 지금 값
 *  - 끄는 동안 값이 바로 바뀌고 (원작 OptionSlider는 손을 뗄 때만), 양 끝 단추로 하나씩 맞춤
 *  - 값이 많아도(1~100) 눈금을 그리지 않음
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Chrome;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.ui.Component;

public abstract class SliderBar extends Component {

	public static final int HEIGHT = 21;
	private static final int BTN = 17, KNOB = 7, GROOVE = 4;

	private int min, max, value;
	private boolean enabled = true;

	private final RedButton minus, plus;
	private final RenderedTextBlock label;
	private final ColorBlock groove, fill;
	private final NinePatch knob;
	private final PointerArea area;

	public SliderBar( int min, int max, int value ){
		super();
		this.min = min;
		this.max = Math.max( min, max );
		this.value = clamp( value );

		add( label = PixelScene.renderTextBlock( 7 ) );
		add( groove = new ColorBlock( 1, 1, 0xFF161412 ) );
		add( fill = new ColorBlock( 1, 1, 0xFFC8442E ) );
		knob = Chrome.get( Chrome.Type.RED_BUTTON );
		knob.size( KNOB, 11 );
		add( knob );
		area = new PointerArea( 0, 0, 0, 0 ){
			private boolean pressed = false;
			@Override
			protected void onPointerDown( PointerEvent event ){
				if (!enabled) return;
				pressed = true;
				knob.brightness( 1.4f );
				Sample.INSTANCE.play( Assets.Sounds.CLICK );
				drag( event );
			}
			@Override
			protected void onDrag( PointerEvent event ){
				if (pressed) drag( event );
			}
			@Override
			protected void onPointerUp( PointerEvent event ){
				if (!pressed) return;
				pressed = false;
				knob.resetColor();
			}
			private void drag( PointerEvent event ){
				float px = camera().screenToCamera( (int) event.current.x, (int) event.current.y ).x;
				float t = (px - groove.x - KNOB / 2f) / Math.max( 1f, groove.width() - KNOB );
				pick( SliderBar.this.min + Math.round( t * (SliderBar.this.max - SliderBar.this.min) ) );
			}
		};
		add( area );
		minus = new RedButton( "-", 9 ){
			@Override
			protected void onClick(){ pick( SliderBar.this.value - 1 ); }
		};
		plus = new RedButton( "+", 9 ){
			@Override
			protected void onClick(){ pick( SliderBar.this.value + 1 ); }
		};
		add( minus );
		add( plus );
		refresh();
	}

	//막대 위에 쓸 글
	protected abstract String label( int value );

	protected abstract void onChange( int value );

	public int value(){
		return value;
	}

	//쓰임이 바뀔 때 (분류마다 끝값이 다름). onChange는 부르지 않음
	public void set( int min, int max, int value, boolean enabled ){
		this.min = min;
		this.max = Math.max( min, max );
		this.value = clamp( value );
		this.enabled = enabled;
		float a = enabled ? 1f : 0.3f;
		knob.alpha( a );
		groove.alpha( a );
		fill.alpha( a );
		refresh();
	}

	private int clamp( int v ){
		return Math.max( min, Math.min( max, v ) );
	}

	private void pick( int v ){
		v = clamp( v );
		if (v == value) return;
		value = v;
		onChange( value );
		refresh();
	}

	private void refresh(){
		label.text( label( value ) );
		label.alpha( enabled ? 1f : 0.5f );
		minus.enable( enabled && value > min );
		plus.enable( enabled && value < max );
		place();
	}

	private void place(){
		if (width <= 0) return;
		label.setPos( x + (width - label.width()) / 2f, y );
		PixelScene.align( label );
		float t = max > min ? (value - min) / (float) (max - min) : 0;
		knob.x = groove.x + t * (groove.width() - KNOB);
		knob.y = groove.y + (GROOVE - 11) / 2f;
		PixelScene.align( knob );
		fill.x = groove.x + 1;
		fill.y = groove.y + 1;
		fill.size( Math.max( 0, knob.x + KNOB / 2f - fill.x ), GROOVE - 2 );
	}

	@Override
	protected void layout(){
		super.layout();
		height = HEIGHT;
		minus.setRect( x, y + 2, BTN, HEIGHT - 2 );
		plus.setRect( x + width - BTN, y + 2, BTN, HEIGHT - 2 );
		groove.x = x + BTN + 2;
		groove.y = y + 13;
		groove.size( width - 2 * BTN - 4, GROOVE );
		area.x = groove.x;
		area.y = y;
		area.width = groove.width();
		area.height = HEIGHT;
		place();
	}
}
